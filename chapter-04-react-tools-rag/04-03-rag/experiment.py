"""4.3 Retrieval-Augmented Generation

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

import json
import re

with open("handbook.json", encoding="utf-8") as file:
    handbook = json.load(file)

print(len(handbook), "passages")
print(handbook[2])

STOP_WORDS = {"a", "an", "and", "are", "be", "can", "do", "does",
              "for", "if", "i", "in", "is", "it", "my", "of", "on",
              "or", "the", "there", "to", "use", "we", "what",
              "when", "with", "you"}


def words(text):
    found = re.findall(r"[a-z0-9]+", text.lower())
    result = set()
    for word in found:
        if word in STOP_WORDS:
            continue
        if word.endswith("s") and len(word) > 3:
            word = word[:-1]  # treat "promotions" like "promotion"
        result.add(word)
    return result


def retrieve(question, passages, k=2):
    query = words(question)
    scored = []
    for passage in passages:
        shared = query & words(passage["title"] + " " + passage["text"])
        if shared:
            scored.append((len(shared), passage["id"], passage))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [passage for _, _, passage in scored[:k]]

for question in [
    "Can a student discount be combined with a promotion?",
    "What happens to unsold sandwiches?",
    "Is there a discount if I use my own coffee mug?",
]:
    hits = retrieve(question, handbook)
    print([passage["id"] for passage in hits], question)

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(y * y for y in b) ** 0.5
    return dot / (norm_a * norm_b)


if MODE == "live":
    question = "Is there a discount if I use my own coffee mug?"
    texts = [question] + [p["title"] + ": " + p["text"]
                          for p in handbook]
    result = client.embeddings.create(
        model="text-embedding-3-small", input=texts
    )
    vectors = [item.embedding for item in result.data]
    ranking = sorted(
        ((cosine(vectors[0], vector), passage["id"])
         for vector, passage in zip(vectors[1:], handbook)),
        reverse=True
    )
    print(ranking[:3])
else:
    print("Embeddings need live mode; offline, compare Listing 4.8.")

rag_instructions = (
    "You answer questions from café staff using only the supplied "
    "sources. Cite the source ID in square brackets after each "
    "claim, for example [H01]. If the sources do not answer the "
    "question, say so and do not guess."
)


def build_prompt(question, passages):
    sources = "\n".join(
        f"[{p['id']}] {p['title']}: {p['text']}" for p in passages
    )
    return (f"Sources:\n{sources or '(no matching sources)'}\n\n"
            f"Question: {question}")

question = "Can a student discount be combined with a promotion?"
hits = retrieve(question, handbook)
answer = get_completion(rag_instructions, build_prompt(question, hits))
print(answer)

cited = set(re.findall(r"\[(H\d+)\]", answer))
retrieved = {passage["id"] for passage in hits}
print("Cited:", sorted(cited), "| all retrieved:", cited <= retrieved)

question = "What happens to unsold sandwiches?"
hits = retrieve(question, handbook)
print("Retrieved:", [passage["id"] for passage in hits])
answer = get_completion(rag_instructions, build_prompt(question, hits))
print(answer)
cited = set(re.findall(r"\[(H\d+)\]", answer))
print("Cited:", sorted(cited), "| all retrieved:", cited <= {p["id"] for p in hits})

question = "Do we sell gluten-free bread?"
hits = retrieve(question, handbook)
print("Retrieved:", [passage["id"] for passage in hits])
answer = get_completion(rag_instructions, build_prompt(question, hits))
print(answer)
cited = set(re.findall(r"\[(H\d+)\]", answer))
print("Cited:", sorted(cited), "| all retrieved:", cited <= {p["id"] for p in hits})

question = "Is there a discount if I use my own coffee mug?"
hits = retrieve(question, handbook)
print("Retrieved:", [passage["id"] for passage in hits])
answer = get_completion(rag_instructions, build_prompt(question, hits))
print(answer)
cited = set(re.findall(r"\[(H\d+)\]", answer))
print("Cited:", sorted(cited), "| all retrieved:", cited <= {p["id"] for p in hits})

import copy

improved = copy.deepcopy(handbook)
improved[6]["title"] = "Reusable cups (own mug discount)"
question = "Is there a discount if I use my own coffee mug?"
print([passage["id"] for passage in retrieve(question, improved)])
