# 1.7 Project: Workshop Planning Assistant

Refine instructions step by step, structure the output, evaluate it and transfer it to a new topic.

Open the notebook in VS Code with the package `.venv` kernel (Section 1.1) and run it from the top. Alternatively, run `python experiment.py` in this folder.

The notebook starts in offline mode: `client` is a stand-in (`offline_client.py`) that returns the stored example responses in `stored_responses.json` for the requests shown in the book. Stored responses are teaching examples written in advance, not model results. To send real requests, configure `.env` at the package root (Section 1.5.2) and set `MODE = "live"`. Live requests may cost money.
