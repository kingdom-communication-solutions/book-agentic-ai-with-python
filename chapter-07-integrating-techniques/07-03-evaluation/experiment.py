"""7.3 Evaluating and Deploying Responsibly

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

from briefing import (QUESTIONS, gather_passages, load_handbook, load_week,
                      run_briefing, stored_review)
facts = load_week("2026-01-12", "2026-01-18")
passages = gather_passages(QUESTIONS, load_handbook())

import json
from briefing import Briefing, check_briefing

faulty = {
    "unknown source": [{"text": "Tea is 20 percent off.",
                        "sources": ["M999"]}],
    "invented number": [{"text": "Tea is 25 percent off on Wednesday.",
                         "sources": ["M009"]},
                        {"text": "Gathering on 14 January.",
                         "sources": ["E009"]}],
    "missing promotion": [{"text": "Gathering on 14 January.",
                           "sources": ["E009"]}],
}
for name, items in faulty.items():
    briefing = Briefing.model_validate_json(json.dumps({"items": items}))
    print(name, "->", check_briefing(briefing, facts, passages))

def limited(complete, max_requests):
    count = 0

    def wrapper(instructions, prompt):
        nonlocal count
        if count >= max_requests:
            raise RuntimeError(f"Request limit of {max_requests} reached.")
        count += 1
        return complete(instructions, prompt)
    return wrapper


capped = limited(get_completion, max_requests=2)

one_request = limited(get_completion, max_requests=1)
try:
    evaluation = run_briefing(one_request, facts, passages, stored_review, max_attempts=2)
    print(evaluation["status"])
except RuntimeError as error:
    print("Stopped:", error)

evaluation_set = [
    # (start, end, what a correct briefing must contain)
    ("2026-01-12", "2026-01-18", "E009 gathering and M009 tea promotion"),
    # TODO: add five cases, including three difficult ones
]
for start, end, expected in evaluation_set:
    week = load_week(start, end)
    print(start, [e["event_id"] for e in week["events"]],
          [p["promotion_id"] for p in week["promotions"]], "|", expected)
