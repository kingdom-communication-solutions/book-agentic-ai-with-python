"""Record live responses so that a notebook can be replayed in offline mode.

Wrap the live client, run the notebook in live mode, then call save(). The file
uses the same format as the book's stored_responses.json, so OfflineClient can
replay exactly the requests you recorded. The file holds your prompts and the
model's responses. It never holds your API key; check it before sharing.
"""
import json
from pathlib import Path

from offline_client import request_key


def _plain(item):
    """Turn a live output item into the dictionary form the offline client uses."""
    if isinstance(item, dict):
        return item
    if hasattr(item, "as_dict"):
        return item.as_dict()
    kind = getattr(item, "type", None)
    if kind == "function_call":
        return {"type": kind, "name": item.name, "arguments": item.arguments,
                "call_id": item.call_id}
    if kind == "message":
        text = "".join(getattr(part, "text", "") or ""
                       for part in getattr(item, "content", []) or [])
        return {"type": "message", "text": text}
    raise TypeError(f"Cannot record an output item of type {kind!r}.")


class _Responses:
    def __init__(self, live, entries):
        self._live = live
        self._entries = entries

    def create(self, *, model, input, instructions=None, **options):
        response = self._live.responses.create(
            model=model, input=input, instructions=instructions, **options)
        recorded_input = input if isinstance(input, str) else [
            _plain(item) for item in input]
        self._entries.append({
            "instructions": instructions,
            "input": request_key(recorded_input),
            "output_items": [_plain(item) for item in response.output
                             if getattr(item, "type", None)
                             in ("message", "function_call")],
        })
        return response


class RecordingClient:
    def __init__(self, live_client, path="stored_responses.json"):
        self.path = Path(path)
        self.entries = []
        self.responses = _Responses(live_client, self.entries)

    def save(self):
        self.path.write_text(json.dumps(self.entries, indent=1,
                                        ensure_ascii=False), encoding="utf-8")
        print(f"Saved {len(self.entries)} responses to {self.path}")
