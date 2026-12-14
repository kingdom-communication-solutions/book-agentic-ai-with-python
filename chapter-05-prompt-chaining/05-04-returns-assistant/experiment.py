"""5.4 Project — Online Shop Returns Assistant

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

from datetime import date

delivery = date.fromisoformat("2026-06-01")
request = date.fromisoformat("2026-07-01")
elapsed_days = (request - delivery).days
print(elapsed_days, 0 <= elapsed_days <= 30)

from returns_chain import Assessment


def assess_return(condition, elapsed_days, reason, policy):
    # TODO Step 4: apply the rules of Table 5.6 in priority order.
    return Assessment(outcome="needs_review", reason="Not implemented yet.",
                      policy_rule="TODO")


for days in (30, 31):
    print(days, assess_return("unused", days, "I changed my mind",
                              policy).model_dump())

from returns_chain import (EXAMPLE_EXTRACTIONS, ReturnRequest, Stop,
                          check_extraction, match_order)

for row in requests:
    request = ReturnRequest(**EXAMPLE_EXTRACTIONS[row["request_id"]])
    try:
        check_extraction(request, row["message"])
        order, elapsed = match_order(request, orders, row["request_date"])
    except Stop as stop:
        print(row["request_id"], "stopped:", stop)
        continue
    assessment = assess_return(order["item_condition"], elapsed,
                               request.return_reason, policy)
    print(row["request_id"], elapsed, "days:", assessment.outcome,
          assessment.policy_rule)

# Steps 2 and 5: your two instructions.
extraction_instructions = """TODO"""
draft_instructions = """TODO"""

if MODE == "live":
    import json
    from returns_chain import ReturnRequest, structured_prompt
    row = requests[0]
    raw = get_completion(structured_prompt(extraction_instructions, ReturnRequest),
                         row["message"])
    print(raw)
else:
    print("Offline: the example extractions above stand in for your extraction stage.")
