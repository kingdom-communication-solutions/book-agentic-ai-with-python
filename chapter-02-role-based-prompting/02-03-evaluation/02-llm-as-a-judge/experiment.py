"""2.3.3 LLM-as-a-Judge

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

explanation_a = (
    "A variable is a name for a value that can never change. "
    "For example, score = 10."
)

system_prompt = (
    "You evaluate a beginner Python explanation. A variable name can be reassigned. "
    "Score correctness, beginner_language and example as 0 or 1. "
    "Explain any factual error briefly. "
    "Return plain JSON with these scores and a reason."
)
user_prompt = f"Evaluate this explanation: {explanation_a}"

response = get_completion(system_prompt, user_prompt)
print(response)

import json

reference = {
    "A": {"correctness": 0, "beginner_language": 1, "example": 1},
    "B": {"correctness": 1, "beginner_language": 1, "example": 1},
}

judgment_a = json.loads(response)
scores_a = {key: judgment_a[key] for key in reference["A"]}
print("A scores:", scores_a, "| matches reference:", scores_a == reference["A"])

explanation_b = (
    "A variable is a name that refers to a value. "
    "For example, score = 10; later, score = 12 makes the name refer to 12."
)
judgment_b = json.loads(get_completion(system_prompt, f"Evaluate this explanation: {explanation_b}"))
scores_b = {key: judgment_b[key] for key in reference["B"]}
print("B scores:", scores_b, "| matches reference:", scores_b == reference["B"])
print("B reason:", judgment_b["reason"])
