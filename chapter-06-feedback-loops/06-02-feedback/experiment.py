"""6.2 Designing Feedback and Revision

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

review_instructions = (
    "Review the announcement against the supplied facts. Identify "
    "omissions and unsupported claims. For each issue, state the "
    "requirement, the observed problem, the evidence and the "
    "correction. Do not invent issues or facts."
)
review = get_completion(review_instructions,
                        f"Facts: {facts}\nDraft: {draft}")
print(review)

approved = "The starting time is missing. Include 10:00."
revision = get_completion(
    instructions,
    f"Facts: {facts}\nCurrent draft: {draft}\nFeedback: {approved}"
)
print(revision)

required = ["reading workshop", "Saturday", "10:00", "library"]
print([d for d in required if d.lower() not in revision.lower()] or "all present")
print("room 12" in revision.lower())
