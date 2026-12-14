"""Report feedback loop for Section 6.4 (classification report).

The predictions are fixed; only the report is revised. Offline, the three
report versions and their reviews are examples written for the book.
"""
import csv, hashlib, json
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field, field_validator, ValidationError

REPORT = 'You are a scientific reporting assistant. Describe only the supplied reference results. Acknowledge both types of classification error. This educational evaluation does not establish clinical suitability or patient diagnosis. Return plain JSON with accuracy, malignant_recall, missed_malignant, summary and limitations. Round proportions to four decimal places. Do not invent conclusions.'
REVISION = 'Revise the current report using the original requirements, reference results and supported feedback. Correct identified problems, preserve supported findings, and return the same five JSON fields.'

class ClassificationReport(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    accuracy: float = Field(ge=0, le=1)
    malignant_recall: float = Field(ge=0, le=1)
    missed_malignant: int = Field(ge=0)
    summary: str
    limitations: str
    @field_validator('summary', 'limitations')
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError('Text must not be blank')
        return value

def from_counts(bb, bm, mb, mm):
    if any(type(x) is not int or x < 0 for x in (bb,bm,mb,mm)) or mb+mm == 0:
        raise ValueError('Invalid counts or undefined malignant recall')
    total=bb+bm+mb+mm
    if total==0: raise ValueError('No samples to evaluate')
    return dict(total=total, correct=bb+mm, benign_as_malignant=bm,
      correctly_identified_malignant=mm, total_malignant=mb+mm,
      missed_malignant=mb, accuracy=round((bb+mm)/total,4),
      malignant_recall=round(mm/(mb+mm),4))

def calculate_reference(actual, predicted):
    if not actual or len(actual)!=len(predicted) or any(x not in ('benign','malignant') for x in [*actual,*predicted]):
        raise ValueError('Invalid paired labels')
    pairs=list(zip(actual,predicted))
    return from_counts(*(pairs.count((a,b)) for a,b in [('benign','benign'),('benign','malignant'),('malignant','benign'),('malignant','malignant')]))

def load_reference(directory=None):
    directory=Path(directory or Path(__file__).resolve().parent)
    if not (directory/'predictions.csv').is_file():
        candidates=[directory.parent/'06-04-classification-report', directory.parent/'06-04-classification-walkthrough']
        fallback=next((x for x in candidates if (x/'predictions.csv').is_file()),None)
        if fallback: directory=fallback
        else: raise FileNotFoundError('Place predictions.csv and reference-results.json beside this module.')
    raw=(directory/'predictions.csv').read_bytes()
    expected=json.loads((directory/'reference-results.json').read_text())
    if hashlib.sha256(raw).hexdigest()!=expected['prediction_sha256']:
        raise ValueError('Prediction file checksum does not match the recorded reference.')
    with (directory/'predictions.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
    ids=[r.get('sample_id','') for r in rows]
    if not rows or any(not value for value in ids) or len(set(ids))!=len(ids):
        raise ValueError('Prediction rows must have unique nonempty sample IDs.')
    calculated=calculate_reference([r['reference_label'] for r in rows],[r['predicted_label'] for r in rows])
    counts=expected['counts']
    pairs={'evaluated_samples':calculated['total'],'correct_predictions':calculated['correct'],
      'malignant_samples':calculated['total_malignant'],'correct_malignant':calculated['correctly_identified_malignant'],
      'missed_malignant':calculated['missed_malignant'],'benign_predicted_malignant':calculated['benign_as_malignant'],
      'benign_samples':calculated['total']-calculated['total_malignant']}
    if any(counts.get(k)!=v for k,v in pairs.items()) or expected['accuracy']!=calculated['accuracy'] or expected['malignant_recall']!=calculated['malignant_recall']:
        raise ValueError('Recorded reference results do not match the paired prediction rows.')
    calculated['prediction_sha256']=hashlib.sha256(raw).hexdigest()
    return calculated

REFERENCE=load_reference()
def check_numbers(report, reference):
    feedback=[]
    for field in ('accuracy','malignant_recall','missed_malignant'):
        actual=getattr(report,field); expected=reference[field]
        if actual!=expected: feedback.append(f'{field}: reported {actual}; expected {expected}. Correct this value.')
    return feedback

V1=json.dumps(dict(accuracy=.99,malignant_recall=1.0,missed_malignant=0,summary='The classifier can diagnose patients.',limitations='No limitations.'))
V2=json.dumps(dict(accuracy=.9860,malignant_recall=.9811,missed_malignant=1,summary='Every malignant sample was identified.',limitations='The model is ready for clinical use.'))
V3=json.dumps(dict(accuracy=.9860,malignant_recall=.9811,missed_malignant=1,summary='141 of 143 samples were classified correctly. Of 53 malignant samples, 52 were identified; one was classified as benign. One benign sample was classified as malignant.',limitations='These results describe only the supplied educational evaluation. They do not establish clinical suitability or support patient diagnosis.'))
REVIEWS={V1:['Remove the unsupported diagnosis claim; describe both recorded errors and educational limitations.'],V2:['One malignant sample was missed, and one benign sample was classified as malignant. Acknowledge both errors and remove the unsupported clinical suitability claim.'],V3:[]}
def offline_completion(versions=(V1,V2,V3)):
    responses=iter(versions)
    def complete(instructions,prompt):
        try:return next(responses)
        except StopIteration:raise RuntimeError('No supplied response remains.') from None
    return complete
def stored_review(raw, report, reference):
    if reference!=REFERENCE or raw not in REVIEWS:return None
    return list(REVIEWS[raw])
def run_loop(complete, reference, review, max_attempts=3):
    if type(max_attempts) is not int or not 1<=max_attempts<=3:raise ValueError('Use one to three attempts')
    history=[]; instructions=REPORT; prompt=json.dumps({'reference':reference}); previous=set()
    def finish(status):return {'status':status,'history':history}
    for attempt in range(1,max_attempts+1):
        entry={'attempt':attempt,'instructions':instructions,'prompt':prompt};history.append(entry)
        try:raw=complete(instructions,prompt)
        except Exception as exc:entry['error']=type(exc).__name__;return finish('request_error')
        entry['raw']=raw
        if not isinstance(raw,str) or not raw.strip():return finish('invalid_response')
        passed=set();feedback=[]
        try:report=ClassificationReport.model_validate_json(raw)
        except ValidationError as exc:
            entry['structure']=False;feedback=['Return valid JSON matching the five-field contract: '+str(exc)]
        else:
            entry['structure']=True;passed.add('structure');feedback=check_numbers(report,reference)
            for field in ('accuracy','malignant_recall','missed_malignant'):
                if getattr(report,field)==reference[field]:passed.add(field)
            try:findings=review(raw,report,dict(reference))
            except Exception as exc:entry['error']=type(exc).__name__;return finish('review_error')
            if findings is None:
                entry.update(feedback=feedback,passed=sorted(passed),regressions=sorted(previous-passed));return finish('awaiting_review')
            if not isinstance(findings,list) or any(not isinstance(x,str) or not x.strip() for x in findings):return finish('invalid_review')
            entry['content_feedback']=findings
            if not findings:passed.add('content')
            feedback+=findings
        entry.update(feedback=feedback,passed=sorted(passed),regressions=sorted(previous-passed))
        if not feedback:return finish('accepted')
        if attempt==max_attempts:return finish('attempt_limit')
        previous=passed;instructions=REVISION
        prompt=json.dumps({'requirements':REPORT,'reference':reference,'current_report':raw,'feedback':feedback})
    return finish('attempt_limit')


offline_review = stored_review
