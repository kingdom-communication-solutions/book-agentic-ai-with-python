"""Offline stand-in for the OpenAI client used in the book's examples (tool-call version, Chapter 4).

client.responses.create(...) returns a stored example response for each request shown in the book, including
tool requests (function calls). It never contacts a model and costs nothing. A stored response is a teaching
example written in advance, not a model result. Requests are matched on the instructions and the complete input,
so offline mode only answers the book's exact requests, in the book's order.
"""
import json
from pathlib import Path


def _norm(text):
    return " ".join((text or "").split())


class Item:
    """One output item: a function call (name, arguments, call_id) or a message (text)."""
    def __init__(self, data):
        self.type = data["type"]
        self.name = data.get("name")
        self.arguments = data.get("arguments")
        self.call_id = data.get("call_id")
        self.text = data.get("text")

    def as_dict(self):
        return {k: v for k, v in vars(self).items() if v is not None}


def request_key(value):
    if isinstance(value, str):
        return _norm(value)
    parts = [item.as_dict() if isinstance(item, Item) else item for item in value]
    return _norm(json.dumps(parts, sort_keys=True, ensure_ascii=False))


class StoredResponse:
    def __init__(self, entry):
        items = entry.get("output_items") or [{"type": "message", "text": entry.get("output", "")}]
        self.output = [Item(data) for data in items]
        self.output_text = "".join(i.text or "" for i in self.output if i.type == "message")
        self.status = "completed"


class _Responses:
    def __init__(self, entries, requests):
        self._entries = entries
        self._requests = requests

    def create(self, *, model, input, instructions=None, **options):
        key = request_key(input)
        self._requests.append({"model": model, "instructions": instructions, "input": key})
        for entry in self._entries:
            if _norm(entry.get("instructions")) == _norm(instructions) and _norm(entry["input"]) == key:
                return StoredResponse(entry)
        raise LookupError(
            "No stored example matches this request. Offline mode covers the requests shown in the book. "
            "To try a new prompt, configure .env (Section 1.5.2) and set MODE = \"live\" in the setup cell.")


class OfflineClient:
    def __init__(self, path="stored_responses.json"):
        entries = json.loads(Path(path).read_text(encoding="utf-8"))
        self.requests = []
        self.responses = _Responses(entries, self.requests)
