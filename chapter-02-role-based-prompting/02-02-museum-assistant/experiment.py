"""2.2 Build the Museum Feedback Assistant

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

feedback_text = """F01: The exhibition labels were too small for me to read comfortably.
F02: I wanted clearer explanations next to the objects.
F03: The labels used specialist terms without explaining them.
F04: I waited a long time at the ticket desk.
F05: The queue at the entrance moved slowly.
F06: I could not find a seat when I needed a rest.
F07: More benches along the exhibition route would help.
F08: The staff were welcoming and helped me find the gallery."""

# Role: the perspective the model should adopt.
role = "You are a museum visitor-feedback analyst."

# Task: the work requested by the user.
task = "Summarize this visitor feedback:"

# Context: the audience, objective and data boundary.
context = (
    "The audience is museum management deciding which visitor "
    "experiences to improve. Use only the supplied comments."
)

# Output expectations: the required response.
output_expectations = (
    "Summarize three recurring improvement themes in concise bullet points. "
    "Add one limitation."
)

system_prompt = f"{role}\n{context}\n{output_expectations}"
user_prompt = f"{task}\n{feedback_text}"

response = get_completion(system_prompt, user_prompt)
print(response)

stages = {
    "baseline": "You are a helpful assistant.",
    "role": role,
    "role + context": f"{role}\n{context}",
    "role + context + output": system_prompt,
}

for name, instructions in stages.items():
    print(f"--- {name} ---")
    print(get_completion(instructions, user_prompt))

refined_system_prompt = (
    system_prompt + "\nSupport each theme with the IDs of the relevant comments."
)
response = get_completion(refined_system_prompt, user_prompt)
print(response)

visitor_context = "The audience is museum visitors seeking a brief overview. Use only the supplied comments."
visitor_system_prompt = f"{role}\n{visitor_context}\n{output_expectations}"
print(get_completion(visitor_system_prompt, user_prompt))

my_system_prompt = "You are a patient course tutor."
my_user_prompt = "Explain why the companion notebooks start in offline mode."

if MODE == "live":
    print(get_completion(my_system_prompt, my_user_prompt))
else:
    print("Offline mode: no stored response exists for your own prompts. Set MODE = \"live\" to send them.")
