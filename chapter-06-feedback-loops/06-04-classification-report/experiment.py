"""6.4 Project — Improve a Classification Report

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

import csv, json

with open("predictions.csv", newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))
pairs = [(r["reference_label"], r["predicted_label"]) for r in rows]
counts = {pair: pairs.count(pair) for pair in set(pairs)}
for pair, count in sorted(counts.items()):
    print(pair, count)
# TODO Step 1: calculate accuracy and malignant recall, rounded to 4 places
with open("reference-results.json", encoding="utf-8") as file:
    recorded = json.load(file)
print(recorded["accuracy"], recorded["malignant_recall"], recorded["missed_malignant"])

from report_loop import ClassificationReport, REFERENCE


def check_numbers(report, reference):
    # TODO Step 3: compare accuracy, malignant_recall and missed_malignant
    return []


REVIEW_QUESTIONS = [
    # TODO Step 3: what must a person check in summary and limitations?
]

from report_loop import V1, V2, V3

for name, raw in [("Version 1", V1), ("Version 2", V2), ("Version 3", V3)]:
    report = ClassificationReport.model_validate_json(raw)
    print(f"--- {name} ---")
    print(report.model_dump())
    print("Number feedback:", check_numbers(report, REFERENCE))

report_instructions = """TODO Step 2"""
revision_instructions = """TODO Step 5"""

if MODE == "live":
    raw = get_completion(report_instructions, json.dumps({"reference": REFERENCE}))
    print(raw)
else:
    print("Offline: the three supplied versions above stand in for model reports.")
