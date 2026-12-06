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


## Local LLM Setup

FinDoc Assistant uses Ollama with the Qwen2.5 3B model for local language model inference without paid API dependencies.

### Prerequisites

- Ollama installed and running.
- Python 3.11 development environment.
- Approximately 1.9 GB of storage for the model weights.

### Download the model

```bash
ollama pull qwen2.5:3b
ollama list
```

### Verify the Ollama server

```bash
curl http://127.0.0.1:11434/api/tags
```

### Verify Python integration

```bash
python -m scripts.check_model
```

### Execute model unit tests

```bash
python -m pytest tests/test_model.py -v
```

### Implementation

The `src/model.py` module provides a configurable Ollama REST API client supporting:

- System and user messages.
- Configurable generation temperature.
- Text and structured JSON responses.
- Request timeout handling.
- Connection and HTTP error handling.
- Invalid and empty response detection.

### Verified Results

Testing environment: Apple Silicon Mac, 16 GB RAM, Python 3.11.18, Ollama 0.40.21.

| Metric | Result |
|---|---|
| Model | Qwen2.5 3B |
| Normal response average latency | 3.275 seconds |
| Structured JSON average latency | 1.455 seconds |
| Unit tests | 7/7 passed |
| Unit test execution time | 0.03 seconds |
| Paid API cost | None |

### Execution Evidence

- `evidence/logs/D3_02_model_setup.txt`
- `evidence/logs/D3_02_model_unit_tests.txt`

### Current Limitations

The standalone language model is not yet connected to the financial document knowledge base. Structured JSON generation does not guarantee factual correctness. The recorded latency values are based on two preliminary executions and are not representative of a comprehensive benchmark. Unit tests simulate API failures using mocking rather than inducing actual server failures.

Document grounding, retrieval, citation validation and conversation memory will be implemented in subsequent development stages.

## Shared Data Contracts and Schema Validation

FinDoc Assistant uses Pydantic to define and validate shared data structures across its application components.

The `src/schemas.py` module implements:

| Schema | Responsibility |
|---|---|
| SourceLocator | PDF page and TXT section/line provenance |
| PageRecord | Extracted document content |
| Chunk | Document passages with stable identifiers |
| Evidence | Retrieved passages and similarity scores |
| IndexManifest | Vector index configuration and metadata |
| ActiveContext | Active conversational context |
| ConversationMessage | Individual conversation messages |
| SessionState | Session context and conversation history |
| ModelAnswer | Structured LLM response |
| Citation | Document source references |
| FinalResponse | Validated application output |
| RankedEvidence | Retrieved chunk identifiers and scores |
| LatencyMetrics | Component execution timings |
| TurnTrace | Conversation execution trace |

### Validation Rules

- PDF page numbers must be positive.
- TXT documents must contain valid section or line references.
- Document text must not be empty.
- Chunk token counts must be positive.
- Cosine similarity scores must be finite and between -1 and 1.
- Chunk overlap must be smaller than chunk size.
- LLM responses must contain status, answer and source IDs.
- Answered responses must contain source IDs or resolved citations.
- Duplicate citations and unexpected fields are rejected.
- Execution latency cannot be negative.
- Unexecuted stages retain null latency values.

### Testing

```bash
python -m pytest tests/test_schemas.py -v
```

Verified results:

- Total schema tests: 42
- Passed: 42
- Failed: 0
- Latest execution time: 0.04 seconds

### Execution Evidence

`evidence/logs/D3_03_schema_unit_tests.txt`

### Limitations

Schema validation ensures structural correctness but does not guarantee factual accuracy or citation grounding. Validation against actual retrieved evidence will be implemented in the RAG component. Session schemas support independent state objects, but persistent session isolation requires separate integration testing.