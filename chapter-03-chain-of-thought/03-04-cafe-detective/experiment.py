"""3.4 Project — Campus Café Detective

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

import pandas as pd
import matplotlib.pyplot as plt

sales = pd.read_csv("sales.csv", parse_dates=["date"])
weather = pd.read_csv("weather.csv", parse_dates=["date"])
calendar = pd.read_csv("academic_calendar.csv", parse_dates=["date"])
events = pd.read_csv("campus_events.csv", parse_dates=["date"])
promotions = pd.read_csv("promotions.csv", parse_dates=["date"])

print(len(sales), "sales rows from", sales["date"].min().date(),
      "to", sales["date"].max().date())
print(sales.head(3))

print(weather.head(3))
print(calendar.head(3))
print(events.head(3))
print(promotions.head(3))

combined = sales.merge(weather, on="date", validate="many_to_one")
combined = combined.merge(calendar, on="date", validate="many_to_one")
combined = combined.merge(
    events[["date", "event_name"]], on="date", how="left",
    validate="many_to_one")
combined = combined.merge(
    promotions[["date", "product_id", "discount_percent"]],
    on=["date", "product_id"], how="left", validate="one_to_one")

print("Rows before and after:", len(sales), len(combined))
print("Revenue unchanged:",
      round(sales["revenue"].sum(), 2) == round(combined["revenue"].sum(), 2))

coffee = combined[combined["product_name"] == "Coffee"]
summary = coffee.groupby("is_lecture_day")["quantity_sold"].agg(
    days="count", total_units="sum", mean_daily_units="mean").round(2)
summary.index = ["Other day", "Lecture day"]
print(summary)

fig, axes = plt.subplots(1, 2, figsize=(10, 3.5))
summary["mean_daily_units"].plot.bar(ax=axes[0], rot=0)
axes[0].set(title="Mean daily coffee sales", ylabel="Coffees per day")
coffee.plot(x="date", y="quantity_sold", ax=axes[1], legend=False)
axes[1].set(title="Daily coffee sales", ylabel="Coffees sold")
fig.tight_layout()
plt.show()

other_days = coffee[~coffee["is_lecture_day"]]
print(other_days["day_of_week"].value_counts())

lecture = summary.loc["Lecture day", "mean_daily_units"]
other = summary.loc["Other day", "mean_daily_units"]
evidence = (summary.to_string()
            + f"\nDifference of means: {lecture - other:.2f} per day.")

system_prompt = ("You are a café data analyst. "
                 "Use only the supplied evidence.")
question = ("How do daily coffee sales differ between lecture days "
            "and other days?")
basic = question + "\n" + evidence + "\nAnswer the question briefly."
cot = (question + "\n" + evidence + "\nGive a short step-by-step "
       "comparison, followed by a conclusion.")

print(get_completion(system_prompt, basic))
print(get_completion(system_prompt, cot))

revised = (cot + " Separate the observed difference from causal claims,"
           " and state one limitation or further comparison needed.")
print(get_completion(system_prompt, revised))

# Step 7 — your own question. Define the groups before calculating.
my_question = ""
# Example: tea on days below 5 °C versus warmer days
# tea = combined[combined["product_name"] == "Tea"].copy()
# tea["cold_day"] = tea["temperature_c"] < 5
# print(tea.groupby("cold_day")["quantity_sold"].agg(
#     days="count", total_units="sum", mean_daily_units="mean").round(2))
