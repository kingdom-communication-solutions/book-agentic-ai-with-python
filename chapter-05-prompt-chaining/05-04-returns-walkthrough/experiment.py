"""5.4.4 Returns Assistant — Worked Solution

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

from returns_chain import load_data

requests, orders, policy = load_data()
for row in requests:
    print(row["request_id"], row["request_date"], row["message"])
print(policy["rule_priority"])

from returns_solution import assess_return, EXTRACT, DRAFT
print(EXTRACT)
print(DRAFT)

from returns_solution import run_case

results = [run_case(get_completion, row, orders, policy) for row in requests]
for r in results:
    outcome = r.get("assessment", {}).get("outcome", "")
    rule = r.get("assessment", {}).get("policy_rule", r.get("stop_reason", ""))
    print(f"{r['request_id']}  {r['status']:16} {outcome:13} {rule}")
print("Model requests:", sum(r["requests"] for r in results))

for r in results:
    print(f"--- {r['request_id']} ---")
    print(r["draft"])
    if r.get("draft_check", {}).get("needs_attention"):
        print("CHECK:", r["draft_check"]["unsupported_actions"])

for days in (30, 31):
    for condition in ("unused", "damaged"):
        a = assess_return(condition, days, "I changed my mind", policy)
        print(days, condition, a.outcome, a.policy_rule)
