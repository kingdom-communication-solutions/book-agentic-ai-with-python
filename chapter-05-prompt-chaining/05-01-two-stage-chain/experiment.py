"""5.1 Understanding Prompt Chaining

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

maintenance_note = (
    "Campus Wi-Fi will be unavailable on Tuesday from 09:00 to 10:00 due to a router replacement. Wired network connections will remain available."
)
extraction_instructions = (
    "Extract the affected service, day and time, reason, and available "
    "alternative from the following maintenance note. Present a labelled "
    "list. If a fact is missing, write \"Not provided\". Do not invent "
    "information."
)
writing_instructions = (
    "Write a short, friendly maintenance notice for university students "
    "and staff using the supplied facts. Include all provided facts. "
    "Do not invent missing information."
)

facts = get_completion(extraction_instructions, maintenance_note)
print(facts)

notice = get_completion(writing_instructions, facts)
print(notice)

museum_note = ("The east gallery will close on Friday from 14:00 to 16:00 for lighting "
               "maintenance. The west gallery remains open.")
if MODE == "live":
    museum_facts = get_completion(extraction_instructions, museum_note)
    print(museum_facts)
else:
    print("Offline: write the labelled facts you expect for the museum note.")
