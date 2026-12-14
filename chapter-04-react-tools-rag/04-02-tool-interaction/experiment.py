"""4.2 Tools and Tool Interaction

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
import pandas as pd

events = pd.read_csv("campus_events.csv")


def get_events(date):
    rows = events[events["date"] == date]
    columns = ["date", "event_name", "expected_attendance"]
    return rows[columns].to_dict("records")


print(get_events("2026-02-11"))
print(get_events("2026-02-12"))

events_tool = {
    "type": "function",
    "name": "get_events",
    "description": (
        "Look up campus events recorded on a date. Attendance is "
        "expected attendance, not actual café visits."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "date": {
                "type": "string",
                "description": "Date in YYYY-MM-DD format."
            }
        },
        "required": ["date"],
        "additionalProperties": False
    },
    "strict": True
}

question = "Was a campus event recorded on 2026-02-11?"
instructions = (
    "You are a café data assistant. Use the tool to look up records. "
    "Answer only from the returned records."
)
messages = [{"role": "user", "content": question}]

response = client.responses.create(
    model=os.getenv("OPENAI_MODEL"),
    instructions=instructions,
    input=messages,
    tools=[events_tool],
    tool_choice={"type": "function", "name": "get_events"}
)

calls = [item for item in response.output
         if item.type == "function_call"]
call = calls[0]
print(call.name, call.arguments, call.call_id)

arguments = json.loads(call.arguments)
if call.name != "get_events" or set(arguments) != {"date"}:
    raise ValueError("Unexpected tool request.")

observation = get_events(arguments["date"])
print(observation)

messages += response.output
messages.append({
    "type": "function_call_output",
    "call_id": call.call_id,
    "output": json.dumps(observation)
})

answer = client.responses.create(
    model=os.getenv("OPENAI_MODEL"),
    instructions=instructions,
    input=messages
)
print(answer.output_text)

question = "Was a campus event recorded on 2026-02-12?"
instructions = (
    "You are a café data assistant. Use the tool to look up records. "
    "Answer only from the returned records."
)
messages = [{"role": "user", "content": question}]

response = client.responses.create(
    model=os.getenv("OPENAI_MODEL"),
    instructions=instructions,
    input=messages,
    tools=[events_tool],
    tool_choice={"type": "function", "name": "get_events"}
)

calls = [item for item in response.output
         if item.type == "function_call"]
call = calls[0]
print(call.name, call.arguments, call.call_id)

arguments = json.loads(call.arguments)
if call.name != "get_events" or set(arguments) != {"date"}:
    raise ValueError("Unexpected tool request.")

observation = get_events(arguments["date"])
print(observation)

messages += response.output
messages.append({
    "type": "function_call_output",
    "call_id": call.call_id,
    "output": json.dumps(observation)
})

answer = client.responses.create(
    model=os.getenv("OPENAI_MODEL"),
    instructions=instructions,
    input=messages
)
print(answer.output_text)

promotions = pd.read_csv("promotions.csv")


def get_promotions(date, product_id):
    # TODO: return the promotions recorded for this product on this date
    return []


print(get_promotions("2026-02-11", "P01"))
print(get_promotions("2026-02-10", "P01"))
