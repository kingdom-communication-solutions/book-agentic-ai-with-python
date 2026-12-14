"""6.4.4 Classification Report — Worked Solution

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

from report_loop import REFERENCE
print(REFERENCE)

def check_numbers(report, reference):
    feedback = []
    for field in ("accuracy", "malignant_recall", "missed_malignant"):
        actual = getattr(report, field)
        expected = reference[field]
        if actual != expected:
            feedback.append(f"{field}: reported {actual}; "
                            f"expected {expected}. Correct this value.")
    return feedback

from report_loop import REFERENCE, run_loop, stored_review

result = run_loop(get_completion, REFERENCE, stored_review)
print(result["status"])
for entry in result["history"]:
    print(entry["attempt"], len(entry["passed"]), "of 5 check groups")

for entry in result["history"]:
    print(f"--- Attempt {entry['attempt']} ---")
    print(entry["raw"])
    for line in entry.get("feedback", []):
        print("FEEDBACK:", line)

from report_loop import V2, offline_completion
stuck = run_loop(offline_completion((V2, V2, V2)), REFERENCE, stored_review)
print(stuck["status"])
