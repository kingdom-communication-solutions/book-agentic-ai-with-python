# 4.2 Tools and Tool Interaction

Section 4.2: one complete tool interaction. Keep `campus_events.csv`, `promotions.csv` beside the notebook.

Open the notebook in VS Code with the package `.venv` kernel (Section 1.1) and run it from the top, or run `python experiment.py` in this folder.

The notebook starts in offline mode: `client` returns the stored example responses in `stored_responses.json`, including tool requests, for the requests shown in the book. Stored responses are teaching examples written in advance, not model results. To send real requests, configure `.env` at the package root (Section 1.5.2) and set `MODE = "live"`. Live requests may cost money; agent runs make several requests.
