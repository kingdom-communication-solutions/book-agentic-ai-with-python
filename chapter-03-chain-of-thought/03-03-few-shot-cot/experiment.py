"""3.3 Few-Shot Chain-of-Thought Prompting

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

problem = """The café has 45 cups and uses 8.
How many cups remain?"""

reasoning_instruction = (
    "Give a short step-by-step calculation and a final answer."
)

worked_examples = """Example 1
Problem: The café has 20 cups and uses 4. How many cups remain?
Solution: Start with 20 cups. Subtract the 4 cups used: 20 - 4 = 16.
Answer: 16 cups remain.

Example 2
Problem: The café has 30 cups and uses 5. How many cups remain?
Solution: Start with 30 cups. Subtract the 5 cups used: 30 - 5 = 25.
Answer: 25 cups remain."""

zero_shot_prompt = problem + "\n" + reasoning_instruction
few_shot_prompt = (
    worked_examples + "\n\nNew problem:\n" + problem
    + "\n" + reasoning_instruction
)

system_prompt = "You are a helpful assistant."
zero_shot_response = get_completion(system_prompt, zero_shot_prompt)
few_shot_response = get_completion(system_prompt, few_shot_prompt)

print("ZERO-SHOT COT RESPONSE")
print(zero_shot_response)
print("\nFEW-SHOT COT RESPONSE")
print(few_shot_response)

expected_cups = 45 - 8
print("Expected cups remaining:", expected_cups)

problem = """The café has 64 cups and uses 19.
How many cups remain?"""

zero_shot_prompt = problem + "\n" + reasoning_instruction
few_shot_prompt = (
    worked_examples + "\n\nNew problem:\n" + problem
    + "\n" + reasoning_instruction
)

system_prompt = "You are a helpful assistant."
zero_shot_response = get_completion(system_prompt, zero_shot_prompt)
few_shot_response = get_completion(system_prompt, few_shot_prompt)

print("ZERO-SHOT COT RESPONSE")
print(zero_shot_response)
print("\nFEW-SHOT COT RESPONSE")
print(few_shot_response)

expected_cups = 64 - 19
print("Expected cups remaining:", expected_cups)
