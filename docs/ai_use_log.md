# AI assistance log (draft; complete and verify as a team)

| Tool | Purpose | Assisted files | Student changes and verification | Member |
|---|---|---|---|---|
| ChatGPT | Draft D1/D2 and synthetic dataset; assemble D3.1 scaffold and setup checker | docs/, data/, README.md, requirements.txt, scripts/check_setup.py | Pending actual review and execution | Pending |

Each member must complete their own AI-use declaration; do not claim unperformed verification.

## AI Assistance Entry — D3.2 Local LLM Integration

- **Date:** 06 December 2026
- **AI tool:** ChatGPT
- **Purpose:** Implementation guidance, code generation, testing support and documentation assistance.
- **Affected files:**
  - `src/model.py`
  - `scripts/check_model.py`
  - `tests/test_model.py`
  - `README.md`
- **AI contribution:** Suggested the Ollama client implementation, structured JSON generation, exception handling and mocked unit tests.
- **Human contribution:** Configured the local development environment, installed Ollama, downloaded the model, integrated the generated code, executed the integration and unit tests, and collected runtime evidence.
- **Verification:** Two successful integration executions and seven passing automated unit tests.
- **Limitations identified:** Potential inaccuracies in standalone LLM responses, limited performance benchmarking and the absence of document grounding at this stage.
- **Evidence:** Actual terminal outputs stored in `evidence/logs/`.