"""7.2 The Café Staff Briefing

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

import json
from briefing import (PRODUCTS, Briefing, Item, read_csv, retrieve, numbers,
                      source_texts, load_handbook)
from pydantic import BaseModel, ConfigDict, Field

def load_week(start, end, folder=None):
    days = [d for d in read_csv("academic_calendar.csv", folder)
            if start <= d["date"] <= end]
    events = [e for e in read_csv("campus_events.csv", folder)
              if start <= e["date"] <= end]
    promotions = [p for p in read_csv("promotions.csv", folder)
                  if start <= p["date"] <= end]
    for p in promotions:
        p["product_name"] = PRODUCTS[p["product_id"]]
    return {"start": start, "end": end, "days": days,
            "events": events, "promotions": promotions}

facts = load_week("2026-01-12", "2026-01-18")
print(facts["events"])
print(facts["promotions"])

QUESTIONS = [
    "What are the opening hours on weekdays, Saturdays and Sundays?",
    "What is the rule for a weekly promotion discount?",
    "Can a student discount be combined with a promotion?",
]


def gather_passages(questions, handbook, k=1):
    found = {}
    for question in questions:
        for passage in retrieve(question, handbook, k=k):
            found[passage["id"]] = passage
    return [found[key] for key in sorted(found)]

passages = gather_passages(QUESTIONS, load_handbook())
print([p["id"] for p in passages])

class Item(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    text: str = Field(min_length=1)
    sources: list[str] = Field(min_length=1)


class Briefing(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    items: list[Item] = Field(min_length=1)

def check_briefing(briefing, facts, passages):
    texts = source_texts(facts, passages)
    feedback = []
    cited = set()
    for number, item in enumerate(briefing.items, start=1):
        unknown = [s for s in item.sources if s not in texts]
        if unknown:
            feedback.append(f"Item {number} cites unknown sources {unknown}.")
            continue
        cited.update(item.sources)
        allowed = set()
        for source in item.sources:
            allowed |= numbers(texts[source])
        extra = sorted(numbers(item.text) - allowed)
        if extra:
            feedback.append(f"Item {number}: the numbers {extra} are not in "
                            f"its sources {item.sources}. Remove or correct "
                            f"them.")
    required = ([e["event_id"] for e in facts["events"]]
                + [p["promotion_id"] for p in facts["promotions"]])
    for source in required:
        if source not in cited:
            feedback.append(f"{source} is not mentioned: {texts[source]}. "
                            f"Add it.")
    return feedback

from briefing import (QUESTIONS, gather_passages, load_handbook,
                      load_week, run_briefing, stored_review)

facts = load_week("2026-01-12", "2026-01-18")
passages = gather_passages(QUESTIONS, load_handbook())
result = run_briefing(get_completion, facts, passages, stored_review,
                      max_attempts=2)
print(result["status"])
for entry in result["history"]:
    print(entry["attempt"], entry["feedback"])

from pydantic import ValidationError

for entry in result["history"]:
    print(f"--- Draft {entry['attempt']} ---")
    try:
        draft = Briefing.model_validate_json(entry["raw"])
    except ValidationError:
        print("Rejected draft (raw):", entry["raw"])
    else:
        for item in draft.items:
            print("-", item.text, item.sources)
    for line in entry.get("feedback", []):
        print("FEEDBACK:", line)

week = load_week("2026-01-26", "2026-02-01")
print(week["events"], week["promotions"])
if MODE == "live":
    live = run_briefing(get_completion, week, passages, lambda b: None)
    print(live["status"])
    for entry in live["history"]:
        print(entry["raw"], entry.get("feedback", []))
