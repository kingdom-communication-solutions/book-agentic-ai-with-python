"""3.2 Zero-Shot Chain-of-Thought Prompting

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

problem = """A café sold 35 sandwiches in the morning
and 52 in the afternoon.
How many sandwiches were sold in total?"""

reasoning_instruction = (
    "Solve the problem step by step and give a short calculation."
)

basic_prompt = problem
zero_shot_cot_prompt = problem + "\n" + reasoning_instruction

system_prompt = "You are a helpful assistant."

basic_response = get_completion(system_prompt, basic_prompt)
cot_response = get_completion(system_prompt, zero_shot_cot_prompt)

print("BASIC RESPONSE")
print(basic_response)
print("\nZERO-SHOT COT RESPONSE")
print(cot_response)

problem = """A café sold 24 coffees at €3 each
and 15 sandwiches at €5 each.
What was the total revenue?"""

basic_prompt = problem
zero_shot_cot_prompt = problem + "\n" + reasoning_instruction

coffee_revenue = 24 * 3
sandwich_revenue = 15 * 5
expected_revenue = coffee_revenue + sandwich_revenue
print("Expected revenue:", expected_revenue)

system_prompt = "You are a helpful assistant."

basic_response = get_completion(system_prompt, basic_prompt)
cot_response = get_completion(system_prompt, zero_shot_cot_prompt)

print("BASIC RESPONSE")
print(basic_response)
print("\nZERO-SHOT COT RESPONSE")
print(cot_response)

reasoning_instruction = """Calculate the revenue for each product.
Then calculate the total revenue.
Present the calculations and a short final answer in euros."""

zero_shot_cot_prompt = problem + "\n" + reasoning_instruction
refined_response = get_completion(system_prompt, zero_shot_cot_prompt)
print(refined_response)

my_problem = """A café sold 18 teas at €2.50 each
and 9 muffins at €3 each.
What was the total revenue?"""
expected = 18 * 2.50 + 9 * 3
print("Expected:", expected)

if MODE == "live":
    print(get_completion(system_prompt, my_problem + "\n" + reasoning_instruction))
else:
    print("Offline: write the response you expect and check its steps against the expected value.")
