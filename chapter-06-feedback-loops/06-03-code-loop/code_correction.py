"""Bounded code-correction loop for Section 6.3.

The loop never executes a model response. It runs only the reviewed
function whose source text matches the response exactly.
"""
import json
import math

TASK = 'Write average_reading(values) for lists of finite int or float readings (excluding bool) and None. Ignore None; return None if no readings remain. Otherwise return the arithmetic mean, including negative values and zero. Assume ordinary magnitudes with representable sums. Return only the Python function, without Markdown fences.'
INSTRUCTIONS = 'Write a simple, readable Python function satisfying the supplied requirements.'
CASES = [([18,20,22],20.0), ([18,None,22],20.0), ([],None), ([None],None), ([-4,0,4],0.0)]
V1 = 'def average_reading(values):\n    return sum(values) / len(values)'
V2 = 'def average_reading(values):\n    readings = [v for v in values if v is not None]\n    return sum(readings) / len(readings)'
V3 = 'def average_reading(values):\n    readings = [v for v in values if v is not None]\n    if not readings:\n        return None\n    return sum(readings) / len(readings)'

def candidate1(values):
    return sum(values) / len(values)

def candidate2(values):
    readings = [v for v in values if v is not None]
    return sum(readings) / len(readings)

def candidate3(values):
    readings = [v for v in values if v is not None]
    if not readings:
        return None
    return sum(readings) / len(readings)

VT = 'def average_reading(values):\n    readings = [v for v in values if v]\n    if not readings:\n        return None\n    return sum(readings) / len(readings)'

def candidate_truthy(values):
    readings = [v for v in values if v]
    if not readings:
        return None
    return sum(readings) / len(readings)

REVIEWED = {V1:candidate1, V2:candidate2, V3:candidate3, VT:candidate_truthy}

def run_tests(function, cases):
    if not cases:
        raise ValueError('At least one test required')
    results = []
    for values, expected in cases:
        row = {'input':list(values), 'expected':expected}
        try:
            actual = function(list(values))
            row['actual'] = actual
            row['passed'] = actual is None if expected is None else type(actual) in (int,float) and math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-9)
        except Exception as exc:
            row.update(error=f'{type(exc).__name__}: {exc}', passed=False)
        results.append(row)
    return results

def format_feedback(results):
    return json.dumps([r for r in results if not r['passed']], ensure_ascii=False)

def run_loop(complete, cases=CASES, max_attempts=3):
    if type(max_attempts) is not int or not 1 <= max_attempts <= 3 or not cases:
        raise ValueError('Use 1–3 attempts and nonempty tests')
    history = []
    prompt = TASK
    previous_passes = set()
    for attempt in range(1,max_attempts+1):
        entry = {'attempt':attempt, 'prompt':prompt}
        history.append(entry)
        try:
            code = complete(INSTRUCTIONS,prompt)
        except Exception as exc:
            entry['error'] = type(exc).__name__
            return {'status':'request_error','history':history}
        entry['code'] = code
        if not isinstance(code,str) or not code.strip():
            return {'status':'invalid_response','history':history}
        function = REVIEWED.get(code)
        if function is None:
            return {'status':'review_required','history':history}
        results = run_tests(function,cases)
        passes = {i for i,r in enumerate(results) if r['passed']}
        entry.update(results=results, regressions=sorted(previous_passes-passes))
        if len(passes)==len(cases):
            return {'status':'tests_passed','history':history}
        if attempt==max_attempts:
            return {'status':'attempt_limit','history':history}
        feedback = format_feedback(results)
        entry['feedback'] = feedback
        prompt = f'Requirements: {TASK}\nCurrent code:\n{code}\nFailed tests: {feedback}\nFix failures and preserve all requirements.'
        previous_passes = passes

def offline_completion(versions=(V1,V2,V3)):
    responses = iter(versions)
    def complete(instructions,prompt):
        return next(responses)
    return complete
