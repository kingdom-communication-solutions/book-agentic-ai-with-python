"""6.3 A Bounded Code-Correction Loop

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

test_cases = [
    ([18, 20, 22], 20.0),
    ([18, None, 22], 20.0),
    ([], None),
    ([None], None),
    ([-4, 0, 4], 0.0),
]

from code_correction import V1, V2, V3
for name, version in [("Version 1", V1), ("Version 2", V2), ("Version 3", V3)]:
    print(f"--- {name} ---")
    print(version)

from code_correction import V1, REVIEWED, run_tests, format_feedback

results = run_tests(REVIEWED[V1], test_cases)
print(sum(r["passed"] for r in results), "of", len(results), "passed")
print(format_feedback(results))

from code_correction import run_loop

result = run_loop(get_completion, test_cases, max_attempts=3)
print(result["status"])
for entry in result["history"]:
    if "results" not in entry:
        print(entry["attempt"], "not executed:", result["status"])
        print(entry.get("code", "No code returned."))
        continue
    passed = sum(r["passed"] for r in entry["results"])
    print(entry["attempt"], passed, "passed",
          "| regressions:", entry["regressions"])

from code_correction import VT, REVIEWED, offline_completion, run_tests

# 1. A test that distinguishes zero from missing
zero_case = [([0, None], 0.0)]
print("Truthy filter:", run_tests(REVIEWED[VT], zero_case))

# 2. Three identical first versions
same = run_loop(offline_completion((V1, V1, V1)), test_cases, max_attempts=3)
print("Same version three times:", same["status"])

# 3. Versions 2, 1, 3: a regression at attempt 2
back = run_loop(offline_completion((V2, V1, V3)), test_cases, max_attempts=3)
print("Regressions:", [entry["regressions"] for entry in back["history"]])

word_count_tests = [
    # TODO: (input, expected) pairs, including one that separates 0 from None
]
print(len(word_count_tests), "tests written")
