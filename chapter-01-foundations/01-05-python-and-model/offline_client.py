"""Offline stand-in for the OpenAI client used in the book's examples.

client.responses.create(...) records each request and returns a stored example response
for the requests shown in the book. It never contacts a model and costs nothing.
A stored response is a teaching example written in advance, not a model result.
"""
import json
from pathlib import Path

LABEL = "[Stored example: no API call]"


def _norm(text):
    return " ".join((text or "").split())


class StoredResponse:
    def __init__(self, text):
        self.output_text = f"{LABEL}\n{text}"
        self.status = "completed"


class _Responses:
    def __init__(self, entries, requests):
        self._entries = entries
        self._requests = requests

    def create(self, *, model, input, instructions=None, **options):
        self._requests.append({"model": model, "instructions": instructions, "input": input})
        for entry in self._entries:
            if _norm(entry.get("instructions")) != _norm(instructions) or _norm(entry["input"]) != _norm(input):
                continue
            if "model" in entry and entry["model"] != model:
                continue
            return StoredResponse(entry["output"])
        raise LookupError(
            "No stored example matches this request. Offline mode covers the requests shown in the book. "
            "To try a new prompt, configure .env (Section 1.5.2) and set MODE = \"live\".")


class OfflineClient:
    def __init__(self, path="stored_responses.json"):
        entries = json.loads(Path(path).read_text(encoding="utf-8"))
        self.requests = []
        self.responses = _Responses(entries, self.requests)
