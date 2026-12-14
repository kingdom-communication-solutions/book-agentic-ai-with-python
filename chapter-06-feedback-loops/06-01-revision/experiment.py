"""6.1 Understanding Feedback Loops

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

facts = "Reading workshop: Saturday, 10:00, in the library."
draft = "Join our reading workshop this Saturday in the library."
feedback = "The starting time is missing. Include 10:00."

instructions = (
    "Revise the announcement using only the supplied facts and "
    "feedback. Keep the correct details. Return only the announcement."
)
revision_prompt = (f"Facts: {facts}\nCurrent draft: {draft}\n"
                   f"Feedback: {feedback}")
revision = get_completion(instructions, revision_prompt)
print(revision)

required = ["reading workshop", "Saturday", "10:00", "library"]
for version, text in [("draft", draft), ("revision", revision)]:
    found = [detail for detail in required
             if detail.lower() in text.lower()]
    print(version, len(found), "of", len(required), found)

added_claim = 'Join our reading workshop this Saturday at 10:00 in the library.' + " Admission is free."
found = [d for d in required if d.lower() in added_claim.lower()]
print(len(found), "of", len(required), "details present")
print("Unsupported claim detected by the check?", "No")

museum_facts = "Guided museum tour: Sunday, 14:00, in the entrance hall."
museum_draft = "Join our guided museum tour this Sunday at 14:00."
museum_feedback = "TODO: write specific feedback."
if MODE == "live":
    if museum_feedback.startswith("TODO"):
        print("Write your specific feedback before sending the exercise request.")
    else:
        print(get_completion(instructions, f"Facts: {museum_facts}\nCurrent draft: "
                             f"{museum_draft}\nFeedback: {museum_feedback}"))
else:
    print("Offline: write the revision you expect, then check it with Listing 6.2.")
