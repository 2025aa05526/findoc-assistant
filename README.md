# FinDoc Assistant — P15

BITS Pilani WILP | Conversational AI | Assignment 1 Phase I. This is the D3.1 development scaffold, not a runnable RAG application yet. D1 and D2 are drafts for team review. All data is fictional and for testing only.

## Setup
Install Python 3.11 and Git. From this directory:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python scripts/check_setup.py
```

Windows PowerShell: use `py -3.11 -m venv .venv`, `.\.venv\Scripts\Activate.ps1` and `Copy-Item .env.example .env`. If activation is blocked, use `.venv\Scripts\python.exe` directly instead of changing security policy.

After a successful local install, record exact versions with `python -m pip freeze > requirements-lock.txt`. Review portability across operating systems; lock snapshots may be platform-specific. Setup checker writes reviewed evidence only when redirected by a member. Ollama model download and testing will be handled in D3.2. No API keys needed for local mode.

## Layout
- `docs/`: D1/D2 design and AI disclosure log.
- `data/documents/`: four synthetic PDFs and a TXT; only this folder will be indexed.
- `data/evaluation/`: reference cases; never index this folder.
- `src/`, `tests/`: implementation and tests to be developed.
- `evidence/`: actual reviewed transcripts, screenshots and logs only.
- `report/`: consolidated report to be prepared.
- `CONTRIBUTIONS.md`: team ownership draft.

## Current limitations
No retrieval, LLM integration, application startup, or conversational test results are implemented yet. Do not tag `assignment-1` until the complete Phase I implementation and evidence are ready. Update README with run commands, architecture, inputs/outputs and limitations as each module is completed.
