# 2.4 Project — Build an Email Safety Assistant

Section 2.4: write the role and the request, test four development emails, refine one instruction and apply your prompt to eight new emails. Keep `emails.csv` beside the notebook.

Open the notebook in VS Code with the package `.venv` kernel (Section 1.1) and run it from the top, or run `python experiment.py` in this folder.

The notebook starts in offline mode: `client` returns the stored example responses in `stored_responses.json` for the requests shown in the book. Stored responses are teaching examples written in advance, some deliberately wrong so that a check has something to find; they are not model results. To send real requests, configure `.env` at the package root (Section 1.5.2) and set `MODE = "live"`. Live requests may cost money.
