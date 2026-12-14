"""5.3 Structured Outputs and Gate Checks

The same code as the notebook. Run it from this folder: python experiment.py
"""

# Setup: run this cell first.
MODE = "offline"  # Change to "live" only after configuring .env (Section 1.5.2). Live requests may cost money.

import os
from dotenv import load_dotenv

load_dotenv()  # Reads .env from this folder or a parent folder, if one exists.

if MODE == "live":
    from openai import OpenAI
    for name in ("OPENAI_API_KEY", "OPENAI_MODEL"):
        value = os.getenv(name, "")
        if not value or value.startswith("YOUR_"):
            raise ValueError(f"Set {name} in the .env file at the package root (Section 1.5.2).")
    client = OpenAI()
elif MODE == "offline":
    from offline_client import OfflineClient
    os.environ["OPENAI_MODEL"] = "offline-example"
    client = OfflineClient("stored_responses.json")
else:
    raise ValueError('Choose MODE = "offline" or MODE = "live".')


# get_completion() from Listing 1.12: the model name comes from .env, so it stays fixed
# while we compare prompts.
def get_completion(system_prompt, user_prompt):
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL"),
        instructions=system_prompt,
        input=user_prompt
    )
    return response.output_text


if MODE == "offline":
    print("Mode: offline. Every response in this notebook is a stored example written for the book, not a model result.")
else:
    print("Mode: live | model:", os.getenv("OPENAI_MODEL"))

from interview_chain import load_interviews, QUESTION

interviews = load_interviews()
print(QUESTION)
for row in interviews:
    print(row["interview_id"], row["excerpt"])

from pydantic import BaseModel


class Evidence(BaseModel):
    interview_id: str
    quotation: str


statement = Evidence.model_validate_json(
    '{"interview_id": "I03", '
    '"quotation": "Recorded lectures help me study at my own pace."}'
)
print(statement.interview_id, "|", statement.quotation)

class Extraction(BaseModel):
    statements: list[Evidence]


class Theme(BaseModel):
    name: str
    description: str
    evidence: list[Evidence]


class Analysis(BaseModel):
    themes: list[Theme]
    individual_observations: list[Evidence]

import json
from interview_chain import EXTRACT, Extraction, structured_prompt

instructions = structured_prompt(EXTRACT, Extraction)
user_prompt = json.dumps({"question": QUESTION, "data": interviews})
raw_extraction = get_completion(instructions, user_prompt)
extraction = Extraction.model_validate_json(raw_extraction)
print(len(extraction.statements), "statements")

sources = {row["interview_id"]: row["excerpt"] for row in interviews}
for statement in extraction.statements:
    key, quote = statement.interview_id, statement.quotation
    supported = key in sources and quote.strip() != "" \
        and quote in sources[key]
    print(key, supported)

from interview_chain import THEMES, Analysis, check_extraction
from interview_chain import check_analysis

check_extraction(extraction, interviews)
raw_analysis = get_completion(
    structured_prompt(THEMES, Analysis),
    json.dumps({"question": QUESTION, "data": extraction.model_dump()})
)
analysis = Analysis.model_validate_json(raw_analysis)
check_analysis(analysis, extraction)
for theme in analysis.themes:
    ids = [e.interview_id for e in theme.evidence]
    print(theme.name, ids)

from interview_chain import run_chain

result = run_chain(get_completion, interviews)
print(result["status"])
print(result["report"])

import json
from interview_chain import scripted_completion

good_extraction = json.dumps({"statements": [
    {"interview_id": r["interview_id"], "quotation": r["excerpt"]}
    for r in interviews]})
ev = json.loads(good_extraction)["statements"]
good_analysis = json.dumps({"themes": [
    {"name": "Learning flexibility", "description": "Replay, own pace.",
     "evidence": [ev[0], ev[2]]},
    {"name": "Technical barriers", "description": "Connectivity, navigation.",
     "evidence": [ev[1], ev[3]]}], "individual_observations": []})

cases = {
    "no interview ID": [json.dumps({"statements": [
        {"quotation": ev[0]["quotation"]}]})],
    "quotation is a number": [json.dumps({"statements": [
        {"interview_id": "I01", "quotation": 5}]})],
    "invented quotation": [json.dumps({"statements": [
        {"interview_id": "I03",
         "quotation": "Recorded lectures improve exam grades."}]})],
    "themes drop I04": [good_extraction, json.dumps({"themes": [
        {"name": "Learning flexibility", "description": "Replay, own pace.",
         "evidence": [ev[0], ev[2]]},
        {"name": "Connectivity", "description": "Unstable connection.",
         "evidence": [ev[1]]}], "individual_observations": []})],
    "report claims a cause": [good_extraction, good_analysis,
        "Recorded lectures cause better grades for all students (I01, I03)."],
}
for name, responses in cases.items():
    result = run_chain(scripted_completion(responses), interviews)
    print(f"{name:22} -> {result['status']:16}",
          result.get("stage", ""), result.get("error", ""))
