"""4.5.4 City Visit — Worked Solution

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

attractions = pd.read_csv("attractions.csv")
opening = pd.read_csv("opening_hours.csv", keep_default_na=False)
weather = pd.read_csv("weather.csv")
travel = pd.read_csv("travel_times.csv")
with open("city_guide.json", encoding="utf-8") as file:
    guide = json.load(file)


def get_attractions(interest):
    match = attractions["interests"].str.split(";").apply(lambda xs: interest in xs)
    return attractions[match].to_dict("records")


def get_opening_hours(attraction_id, date):
    rows = opening[(opening["attraction_id"] == attraction_id) & (opening["date"] == date)]
    return rows[["attraction_id", "status", "opens", "closes"]].to_dict("records")


def get_weather(date):
    return weather[weather["date"] == date].to_dict("records")


def get_travel_time(origin_id, destination_id):
    rows = travel[(travel["origin_id"] == origin_id) & (travel["destination_id"] == destination_id)]
    return rows.to_dict("records")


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

def search_city_guide(query):
    return retrieve(query, guide)


print(get_opening_hours("A06", "2026-06-15"), get_opening_hours("A99", "2026-06-15"))
print([passage["id"] for passage in search_city_guide("Heritage House visits")])

def function_tool(name, description, properties):
    return {
        "type": "function", "name": name, "description": description,
        "parameters": {
            "type": "object", "properties": properties,
            "required": list(properties), "additionalProperties": False
        },
        "strict": True
    }



FUNCTIONS = {"get_attractions": get_attractions,
             "get_opening_hours": get_opening_hours,
             "get_weather": get_weather,
             "get_travel_time": get_travel_time,
             "search_city_guide": search_city_guide}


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

ID = {"type": "string", "description": "Attraction ID, for example A01."}
DATE = {"type": "string", "description": "Date in YYYY-MM-DD format."}

city_tools = [
    function_tool("get_attractions", "Attractions with an interest "
                  "(history, art or science): price, minutes, setting.",
                  {"interest": {"type": "string", "description": "One interest."}}),
    function_tool("get_opening_hours", "Status and opening hours of an "
                  "attraction on a date. An empty list means no record.",
                  {"attraction_id": ID, "date": DATE}),
    function_tool("get_weather", "Recorded weather for a date.", {"date": DATE}),
    function_tool("get_travel_time", "Walking minutes from one attraction "
                  "to another. An empty list means no record.",
                  {"origin_id": ID, "destination_id": ID}),
    function_tool("search_city_guide", "Search the city guide. Returns "
                  "passages with source IDs.",
                  {"query": {"type": "string", "description": "Search words."}}),
]

city_instructions = """You are a city visit planning assistant.
Use the tools to plan a feasible one-day itinerary for the visitor.
For every attraction you choose, check its opening hours on the date
and search the city guide for rules about visiting it. Check the
weather and the walking time between consecutive attractions.
Use only returned records and cited guide passages (source IDs).
Do not invent prices, times or rules. If a feasible plan cannot be
established, say what is missing.
Look up only the attractions you are considering, and search the guide
once for each attraction you choose. Stop and answer as soon as you
can propose and justify a plan.
Give for each stop: ID, name, arrival and departure time, admission;
for each walk: minutes; then the total admission and how the plan
meets each requirement."""

visitor_request = (
    "I would like to explore the city on 15 June 2026, from 10:00 to 17:00. "
    "I enjoy history and art and would like to visit three different "
    "attractions. My admission budget is €40. I will walk between locations. "
    "Please check opening hours and the weather before suggesting a plan."
)

plan = run_agent(visitor_request, city_instructions, city_tools, max_steps=16)
print(plan)

def to_minutes(hhmm):
    hours, minutes = map(int, hhmm.split(":"))
    return hours * 60 + minutes


def check_itinerary(stops, budget=40, date="2026-06-15",
                    day_start="10:00", day_end="17:00"):
    """stops: list of (attraction_id, start, end) in visiting order."""
    problems, total = [], 0
    for number, (aid, start, end) in enumerate(stops):
        record = attractions[attractions["attraction_id"] == aid]
        if record.empty:
            problems.append(f"{aid}: unknown attraction")
            continue
        record = record.iloc[0]
        total += int(record["admission_eur"])
        hours = get_opening_hours(aid, date)
        if not hours or hours[0]["status"] != "open":
            problems.append(f"{aid}: not open on {date}")
        elif not (to_minutes(hours[0]["opens"]) <= to_minutes(start)
                  and to_minutes(end) <= to_minutes(hours[0]["closes"])):
            problems.append(f"{aid}: visit outside opening hours")
        if to_minutes(end) - to_minutes(start) < record["visit_minutes"]:
            problems.append(f"{aid}: shorter than {record['visit_minutes']} min")
        if number > 0:
            previous_id, _, previous_end = stops[number - 1]
            walk = get_travel_time(previous_id, aid)
            if not walk:
                problems.append(f"{previous_id}->{aid}: no walking time recorded")
            elif to_minutes(start) - to_minutes(previous_end) < walk[0]["walking_minutes"]:
                problems.append(f"{previous_id}->{aid}: not enough walking time")
    if stops and (to_minutes(stops[0][1]) < to_minutes(day_start)
                  or to_minutes(stops[-1][2]) > to_minutes(day_end)):
        problems.append("outside the visitor's day")
    if total > budget:
        problems.append(f"admission {total} exceeds budget {budget}")
    print(f"Admission: {total} of {budget}")
    print("Problems:", problems or "none found in the records")
    return problems

reference = [("A01", "10:00", "11:30"), ("A02", "11:50", "13:20"),
             ("A03", "14:00", "15:00")]
check_itinerary(reference)

# G03 (read in the guide): guided visits start on the hour; the last at 15:00.
heritage_start = "14:00"
print("G03 rule kept:", heritage_start.endswith(":00") and heritage_start <= "15:00")
print("A 13:35 start would keep it:", "13:35".endswith(":00"))
