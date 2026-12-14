"""1.5 Connecting Python to a Language Model: generated from the notebook of the same name.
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

response = client.responses.create(
    model=os.getenv("OPENAI_MODEL"),
    input="Explain what an AI agent is in a few sentences."
)
print(response.output_text)

system_prompt = """You are an AI teaching assistant.
Explain technical concepts in simple language
and use practical examples."""

user_prompt = """Explain what an AI agent is."""

response = client.responses.create(
    model=os.getenv("OPENAI_MODEL"),
    instructions=system_prompt,
    input=user_prompt
)
print(response.output_text)

def get_completion(system_prompt, user_prompt):
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL"),
        instructions=system_prompt,
        input=user_prompt
    )
    return response.output_text

system_prompt = """You are an AI teaching assistant.
Explain technical concepts in simple language
and use practical examples."""

user_prompt = """Explain what an AI agent is."""

response = get_completion(system_prompt, user_prompt)
print(response)

system_prompt = """You are a friendly Python tutor.
Explain programming concepts using simple language
and practical examples."""

user_prompt = """What is a variable in Python?"""

response = get_completion(system_prompt, user_prompt)
print(response)

age = 25
print(age)

user_prompt = """Explain what a Python list is to a beginner.
Provide a simple Python example."""

response = get_completion(system_prompt, user_prompt)
print(response)

if MODE == "offline":
    previous, latest = client.requests[-2], client.requests[-1]
    print("Previous request:", previous)
    print("Latest request:  ", latest)
    assert previous["instructions"] == latest["instructions"]
    assert previous["input"] != latest["input"]
    print("Check passed: the instructions stayed the same; only the user prompt changed.")
else:
    print("In live mode, compare the two prompts in the cells above.")
