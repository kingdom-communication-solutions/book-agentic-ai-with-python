"""1.6 Model Selection: Compare Responses: generated from the notebook of the same name.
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

def get_completion(system_prompt, user_prompt, model):
    response = client.responses.create(
        model=model,
        instructions=system_prompt,
        input=user_prompt
    )
    return response.output_text

system_prompt = """You are a Python tutor.
Explain programming concepts clearly
using simple language and examples."""

user_prompt = """Explain the difference between a Python list
and a tuple to a beginner."""

if MODE == "offline":
    MODEL_A, MODEL_B = "example-model-a", "example-model-b"
else:
    MODEL_A, MODEL_B = "YOUR_MODEL_NAME", "YOUR_OTHER_MODEL_NAME"  # replace both
print(MODEL_A, "|", MODEL_B)

response = get_completion(
    system_prompt,
    user_prompt,
    model=MODEL_A
)
print(response)

response = get_completion(
    system_prompt,
    user_prompt,
    model=MODEL_B
)
print(response)

colours = ["red", "green"]
colours.append("blue")
print("List after append:", colours)

point = (3, 4)
try:
    point[0] = 5
except TypeError as error:
    print("Changing a tuple fails:", error)
print("Does a tuple have append()?", hasattr(point, "append"))

evaluation = {
    "Model A": {"accuracy": "", "clarity": "", "relevance": "", "speed": "not measured", "cost": "not measured"},
    "Model B": {"accuracy": "", "clarity": "", "relevance": "", "speed": "not measured", "cost": "not measured"},
}
for model_name, scores in evaluation.items():
    print(model_name, scores)
