"""4.4 Building a ReAct Agent with Retrieval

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
import re
import pandas as pd

sales = pd.read_csv("sales.csv")
events = pd.read_csv("campus_events.csv")
promotions = pd.read_csv("promotions.csv")
with open("handbook.json", encoding="utf-8") as file:
    handbook = json.load(file)


def get_sales(date, product_id):
    rows = sales[(sales["date"] == date) & (sales["product_id"] == product_id)]
    return rows[["date", "product_name", "quantity_sold"]].to_dict("records")


def get_events(date):
    rows = events[events["date"] == date]
    return rows[["date", "event_name", "expected_attendance"]].to_dict("records")


def get_promotions(date, product_id):
    rows = promotions[(promotions["date"] == date) & (promotions["product_id"] == product_id)]
    return rows[["date", "product_id", "discount_percent"]].to_dict("records")


STOP_WORDS = {"a", "an", "and", "are", "be", "can", "do", "does",
              "for", "if", "i", "in", "is", "it", "my", "of", "on",
              "or", "the", "there", "to", "use", "we", "what",
              "when", "with", "you"}


def words(text):
    found = re.findall(r"[a-z0-9]+", text.lower())
    result = set()
    for word in found:
        if word in STOP_WORDS:
            continue
        if word.endswith("s") and len(word) > 3:
            word = word[:-1]  # treat "promotions" like "promotion"
        result.add(word)
    return result


def retrieve(question, passages, k=2):
    query = words(question)
    scored = []
    for passage in passages:
        shared = query & words(passage["title"] + " " + passage["text"])
        if shared:
            scored.append((len(shared), passage["id"], passage))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [passage for _, _, passage in scored[:k]]

def search_handbook(query):
    return retrieve(query, handbook)


print(get_sales("2026-02-10", "P01"), get_events("2026-02-10"))
print([passage["id"] for passage in search_handbook("promotion discount rules")])

def function_tool(name, description, properties):
    return {
        "type": "function", "name": name, "description": description,
        "parameters": {
            "type": "object", "properties": properties,
            "required": list(properties), "additionalProperties": False
        },
        "strict": True
    }


DATE = {"type": "string", "description": "Date in YYYY-MM-DD format."}
PRODUCT = {"type": "string", "description": "Product ID; coffee is P01."}
QUERY = {"type": "string", "description": "Search words."}

tools = [
    function_tool("get_sales", "Quantity sold for a product on a date. "
                  "An empty list means no record.",
                  {"date": DATE, "product_id": PRODUCT}),
    function_tool("get_events", "Campus events recorded on a date. "
                  "Attendance is expected, not café visits.",
                  {"date": DATE}),
    function_tool("get_promotions", "Promotions recorded for a product "
                  "on a date.", {"date": DATE, "product_id": PRODUCT}),
    function_tool("search_handbook", "Search the café staff handbook. "
                  "Returns passages with source IDs.", {"query": QUERY}),
]

agent_instructions = """You are a café data analyst.
Use the tools to investigate the question. Use only the returned
records and handbook passages, and cite handbook source IDs.
Report the coffee sales for each date and the change
(later minus earlier). Report relevant events and promotions.
Do not state a cause: these records cannot establish one.
If a record is missing, say so; never treat it as zero."""

FUNCTIONS = {"get_sales": get_sales, "get_events": get_events,
             "get_promotions": get_promotions,
             "search_handbook": search_handbook}


def run_agent(question, instructions, tools, max_steps=12):
    messages = [{"role": "user", "content": question}]
    for step in range(1, max_steps + 1):
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL"), instructions=instructions,
            input=messages, tools=tools, parallel_tool_calls=False
        )
        messages += response.output
        calls = [item for item in response.output
                 if item.type == "function_call"]
        if not calls:
            return response.output_text
        call = calls[0]
        arguments = json.loads(call.arguments)
        offered = {tool["name"] for tool in tools}
        if call.name in offered and call.name in FUNCTIONS:
            observation = FUNCTIONS[call.name](**arguments)
        else:
            observation = {"error": "Unknown tool."}
        print(f"Step {step}: {call.name} {arguments}")
        messages.append({"type": "function_call_output",
                         "call_id": call.call_id,
                         "output": json.dumps(observation)})
    return "Step limit reached: the investigation is unfinished."

question = (
    "How did coffee sales change between 2026-02-10 and 2026-02-11? "
    "Which recorded events or promotions are relevant, and does the "
    "promotion follow the café's promotion rules?"
)
report = run_agent(question, agent_instructions, tools)
print(report)

earlier = get_sales("2026-02-10", "P01")
later = get_sales("2026-02-11", "P01")
if earlier and later:
    change = later[0]["quantity_sold"] - earlier[0]["quantity_sold"]
    print("Checked change:", change)
else:
    print("A sales record is missing: the change cannot be checked.")
print(search_handbook("promotion discount rules")[0]["text"])

calendar = pd.read_csv("academic_calendar.csv")


def get_calendar(date):
    rows = calendar[calendar["date"] == date]
    columns = ["date", "day_of_week", "is_lecture_day", "is_holiday"]
    return rows[columns].to_dict("records")


FUNCTIONS["get_calendar"] = get_calendar
tools_v2 = tools + [function_tool(
    "get_calendar", "Academic calendar for a date: weekday, lecture "
    "day, holiday.", {"date": DATE})]
instructions_v2 = (agent_instructions
                   + "\nCheck the academic calendar for every date.")

report_v2 = run_agent(question, instructions_v2, tools_v2)
print(report_v2)
