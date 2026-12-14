# Agentic AI with Python — learner companion

Version **0.8.1** — teaching edition, Chapters 1–7. This package holds the notebooks and scripts for the book *Agentic AI with Python*, the course and the video series. `CONTENTS.md` lists each activity and its notebook. No API keys or private instructor/assignment solutions are included. The book’s learner-facing worked walkthroughs are included.

Chapters 1–7 are complete in this release: the whole teaching edition. Materials for the November 2026 edition of the book remain available in release `v0.3.20-preview`.

## Start here (Section 1.1)

1. Install Python 3.10 or later and VS Code with the **Python** and **Jupyter** extensions (Microsoft).
2. In VS Code, choose **File → Open Folder** and open this folder (it contains `README.md`, `COMPANION_VERSION` and `requirements.txt`).
3. Choose **Terminal → New Terminal** and create the environment:

macOS or Linux:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

4. Open the notebook for your activity, choose **Select Kernel → Python Environments** and select the interpreter inside `.venv`. Run cells with **Shift+Enter**.
5. Check: open `chapter-01-foundations/01-02-readiness/01-02-readiness.ipynb` and run the first two code cells. The second prints `84729` and the customer's message. Your workspace is ready.

## Offline and live mode (Sections 1.1.3 and 1.5.2)

Every Chapter 1–7 activity runs offline: no account, no API key, no cost. Notebooks that talk to a model start with `MODE = "offline"`; their `client` is a stand-in that returns stored example responses for the requests shown in the book. Stored responses are written in advance and are not evidence of how a model behaves.

For live requests, copy `.env.example` to `.env` in this folder, enter your own OpenAI API key and a model ID, and set `MODE = "live"` in the notebook's setup cell. Live requests may cost money. Never put a key in a notebook, a screenshot or a repository; `.gitignore` already excludes `.env`.
