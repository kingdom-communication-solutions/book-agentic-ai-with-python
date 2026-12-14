# 7.4 Final Project — Your Own Agentic Application

Section 7.4: the final project starter.

Open the notebook in VS Code with the package `.venv` kernel and run it from the top, or run `python experiment.py` in this folder.

Offline mode (the default) returns stored example responses written for the book, for the requests shown in the book only. To send real requests, configure `.env` (Section 1.5.2) and set `MODE = "live"`. Live requests may cost money.

## Recording live responses

`recorder.py` wraps the live client. After a live run, `client.save()` writes `stored_responses.json` in the same format as the book's examples, so the notebook replays offline for anyone who assesses it. The file contains your prompts and the model's responses, never your API key. Check it before sharing.

Note: `get_completion()` in the setup cell uses the global `client`. Wrap the client before your first request.
