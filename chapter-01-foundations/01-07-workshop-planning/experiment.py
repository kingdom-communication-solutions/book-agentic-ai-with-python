"""1.7 Project: Workshop Planning Assistant: generated from the notebook of the same name.
Run from any folder: python experiment.py
"""

from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)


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

print("Mode:", MODE, "| model:", os.getenv("OPENAI_MODEL"))

def get_completion(system_prompt, user_prompt, model):
    response = client.responses.create(
        model=model,
        instructions=system_prompt,
        input=user_prompt
    )
    return response.output_text

MODEL = os.getenv("OPENAI_MODEL")

system_prompt = """You are a helpful AI assistant."""

user_prompt = """Create a workshop plan for a two-hour
introductory workshop on Artificial Intelligence."""

response = get_completion(
    system_prompt,
    user_prompt,
    model=MODEL
)
print(response)

system_prompt = """You are an experienced workshop facilitator
specialising in introductory AI education.
Design engaging and practical workshops
for beginners."""

response = get_completion(
    system_prompt,
    user_prompt,
    model=MODEL
)
print(response)

system_prompt = """You are an experienced workshop facilitator
specialising in introductory AI education.
Design engaging and practical workshops
for beginners.
The participants have no prior AI knowledge.
They have laptops and internet access.
Use free tools only.
Combine short explanations with
hands-on activities."""

response = get_completion(
    system_prompt,
    user_prompt,
    model=MODEL
)
print(response)

system_prompt = """You are an experienced workshop facilitator
specialising in introductory AI education.
Design engaging and practical workshops
for beginners.
The participants have no prior AI knowledge.
They have laptops and internet access.
Use free tools only.
Combine short explanations with
hands-on activities.
The workshop must last exactly 120 minutes.
Present the plan as a Markdown table
with these columns:
Time | Topic | Activity | Learning Outcome
Ensure the time allocations add up
to exactly 120 minutes."""

response = get_completion(
    system_prompt,
    user_prompt,
    model=MODEL
)
print(response)

import re

def check_duration(programme, required_minutes=120):
    """Read the Time column (for example 00:15–00:35) and check that the sessions are continuous."""
    sessions = re.findall(r"(\d{2}):(\d{2})\s*[–-]\s*(\d{2}):(\d{2})", programme)
    if not sessions:
        return "No times found: the response is not in the requested table format."
    minutes = [(int(h1) * 60 + int(m1), int(h2) * 60 + int(m2)) for h1, m1, h2, m2 in sessions]
    gaps = [f"{end // 60:02d}:{end % 60:02d}" for (_, end), (start, _) in zip(minutes, minutes[1:]) if start != end]
    total = sum(end - start for start, end in minutes)
    if gaps:
        return f"{total} minutes of sessions; gap or overlap after {', '.join(gaps)}."
    if total != required_minutes:
        return f"Sessions are continuous but total {total} minutes, not {required_minutes}."
    return f"Sessions are continuous and total {required_minutes} minutes."

print(check_duration(response))

evaluation = {
    "Duration": "",           # Does the programme total 120 minutes?
    "Audience": "",           # Is it suitable for beginners?
    "Activities": "",         # Can participants realistically complete them?
    "Resources": "",          # Are the required tools accessible and free?
    "Learning outcomes": "",  # Does each session contribute to the workshop's goal?
}
for criterion, judgement in evaluation.items():
    print(f"{criterion}: {judgement or '(not yet evaluated)'}")

user_prompt = """Create a workshop plan for a two-hour
introductory workshop on Data Science."""

response = get_completion(
    system_prompt,
    user_prompt,
    model=MODEL
)
print(response)

print(check_duration(response))
