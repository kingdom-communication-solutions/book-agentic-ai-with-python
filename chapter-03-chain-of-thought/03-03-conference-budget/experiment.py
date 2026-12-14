"""3.3.4 Guided Practice — Conference Travel Budget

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

budget, nights, nightly_rate = 500, 3, 80
transport, registration = 60, 120
meal_days, daily_meals = 3, 20


def calculate_reference(budget, nights, nightly_rate, transport,
                        registration, meal_days, daily_meals):
    accommodation = nights * nightly_rate
    meals = meal_days * daily_meals
    total = accommodation + transport + registration + meals
    return total, budget - total


expected = calculate_reference(budget, nights, nightly_rate, transport,
                               registration, meal_days, daily_meals)
print("Total and balance:", expected)

common = """You are a conference travel budget assistant for students.
Use only the supplied budget and expenses. Do not invent missing costs.
Report the total expenses, the remaining amount or shortfall, and
whether the listed expenses are covered, in euros."""

reasoning = """Calculate each expense separately. Add the expenses.
Compare the total with the available budget.
Show concise calculations."""

examples = """Example 1
Problem: Budget €400; 2 nights at €70; transport €50;
registration €100; meals for 2 days at €15 per day.
Solution: Accommodation = 2 * 70 = €140. Meals = 2 * 15 = €30.
Total = 140 + 50 + 100 + 30 = €320. Remaining = 400 - 320 = €80.
Answer: Covered; €80 remains.

Example 2
Problem: Budget €300; 2 nights at €90; transport €70;
registration €80; meals for 2 days at €20 per day.
Solution: Accommodation = 2 * 90 = €180. Meals = 2 * 20 = €40.
Total = 180 + 70 + 80 + 40 = €370. Shortfall = 370 - 300 = €70.
Answer: Not covered; an additional €70 is needed."""

system_prompts = {
    "Basic": common,
    "Zero-shot CoT": common + "\n\n" + reasoning,
    "Few-shot CoT": common + "\n\n" + reasoning + "\n\n" + examples,
}

def make_user_prompt(budget, nights, nightly_rate, transport,
                     registration, meal_days, daily_meals):
    return (
        "Does my budget cover these conference expenses?\n"
        f"Available budget: €{budget}\n"
        f"Accommodation: {nights} nights at €{nightly_rate} per night\n"
        f"Transport: €{transport}\n"
        f"Registration: €{registration}\n"
        f"Meals: {meal_days} days at €{daily_meals} per day"
    )


user_prompt = make_user_prompt(budget, nights, nightly_rate, transport,
                               registration, meal_days, daily_meals)

for name, system_prompt in system_prompts.items():
    print(f"--- {name} ---")
    print(get_completion(system_prompt, user_prompt))

for new_budget in (450, 480):
    total, balance = calculate_reference(
        new_budget, nights, nightly_rate, transport,
        registration, meal_days, daily_meals)
    print(f"Budget €{new_budget}: total €{total}, balance €{balance}")

for new_budget in (450, 480):
    changed = make_user_prompt(new_budget, nights, nightly_rate, transport,
                               registration, meal_days, daily_meals)
    if MODE == "live":
        for name, system_prompt in system_prompts.items():
            print(f"--- {name}, budget €{new_budget} ---")
            print(get_completion(system_prompt, changed))
    else:
        print(f"Offline: write your predicted assessment for €{new_budget}.")

decision_rule = """If the total is less than or equal to the budget,
the listed expenses are covered.
If the total exceeds the budget, report the shortfall."""

refined_prompt = system_prompts["Zero-shot CoT"] + "\n\n" + decision_rule
exact_budget = make_user_prompt(480, nights, nightly_rate, transport,
                                registration, meal_days, daily_meals)

for name, prompt in [("Original", system_prompts["Zero-shot CoT"]),
                     ("Refined", refined_prompt)]:
    print(f"--- {name} ---")
    print(get_completion(prompt, exact_budget))

workshop = calculate_reference(360, 2, 75, 65, 90, 2, 18)
print("Expected total and balance:", workshop)
workshop_prompt = make_user_prompt(360, 2, 75, 65, 90, 2, 18)
print(workshop_prompt)

if MODE == "live":
    for name, system_prompt in system_prompts.items():
        print(f"--- {name} ---")
        print(get_completion(system_prompt, workshop_prompt))
else:
    print("Offline: write the assessment you expect and check its calculations.")
