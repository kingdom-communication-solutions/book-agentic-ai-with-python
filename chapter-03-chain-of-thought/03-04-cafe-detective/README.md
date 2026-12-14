# 3.4 Project — Campus Café Detective

Section 3.4: load five datasets, calculate a fair comparison, compare a basic and a CoT prompt, refine one instruction and investigate your own question. Python does every calculation; the model explains the evidence you give it. Keep the five CSV files beside the notebook.

Open the notebook in VS Code with the package `.venv` kernel (Section 1.1) and run it from the top, or run `python experiment.py` in this folder.

The notebook starts in offline mode: `client` returns the stored example responses in `stored_responses.json` for the requests shown in the book. Stored responses are teaching examples written in advance, some deliberately wrong so that a check has something to find; they are not model results. To send real requests, configure `.env` at the package root (Section 1.5.2) and set `MODE = "live"`. Live requests may cost money.
