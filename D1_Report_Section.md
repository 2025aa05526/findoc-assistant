# D1 — Problem definition | P15 FinDoc Assistant

**Course:** Conversational AI (S1-26_AIMLCZG521), BITS Pilani WILP  
**Assessment:** Assignment 1 — Phase I  
**Allotted project:** P15 — Document Knowledge Q&A Assistant  
**Application:** Financial Document Knowledge Q&A Assistant (FinDoc Assistant)  
**Status:** Proposed D1 draft; team review required.

## Project allocation
Four-member group; group ID, names, registration numbers and coordinator to be completed by the team. Calculate P = ((A+B+C+D) mod 50)+1 using the last four numerical digits of each member's BITS ID and include the actual computation in the report. P15 is supplied by the user; the IDs have not been independently verified.

## Problem statement
Financial documents contain extensive information about performance, operations, risks and outlook. Investors, analysts, researchers and finance students may spend considerable time searching lengthy reports, while keyword search may fail to match semantically equivalent questions and an ungrounded LLM can produce unsupported financial facts. FinDoc Assistant will support natural-language questions over permitted PDF and TXT documents by extracting text, chunking it, indexing semantic embeddings and retrieving relevant passages for grounded answer generation. It will maintain multi-turn context, validate responses and attach document/page or TXT section references. It will explicitly report insufficient evidence rather than fabricate information. The expected benefit is easier and more traceable access to financial disclosures; no investment recommendations or live market data are provided.

## Users and benefit
Retail investors, financial analysts, equity researchers, finance students and business professionals seeking specific financial disclosures. Conversational interaction supports paraphrases and follow-up questions, avoiding repeated manual searches.

## Scope and constraints
In scope: text-based PDF and TXT ingestion, page/section provenance, semantic retrieval, basic grounded RAG, multi-turn state, structured outputs, evidence fallback, simple text UI and initial evaluation. Out of scope: live prices, investment advice, unsupported numerical calculations or forecasting, OCR, complex table/chart extraction, advanced cross-document synthesis, multi-agent orchestration and image retrieval. Use synthetic/authorized data only; no secrets or personal data; free local execution on available hardware. Basic retrieval may search the collection, but advanced multi-document comparison/synthesis is deferred.

## Selected capabilities
L6 semantic retrieval and L7–L8 grounded RAG. L1–L3 are mandatory. L5 context management supports multi-turn dialogue; it is not a replacement for either selected capability. L4 can be demonstrated through a controlled retrieval function; external tool calling is not a separate selected capability.

## Phase II design-only enhancement
Cross-document synthesis: compare explicitly selected financial disclosures across sources with evidence-level provenance and conflict reporting. No Phase II implementation or testing in Phase I.

## Related D1 artifacts
See requirements.md, lecture_mapping.md, success_criteria.md, use_cases.md and ../data/dataset_manifest.csv. The assignment's D1 report section must include the problem statement and complete use-case table.


---

# D1 — Requirements

## Functional requirements

| ID | Requirement | Lesson |
|---|---|---|
| FR01 | Accept natural-language financial questions and reject empty input | L1–L2 |
| FR02 | Use a conversation manager to select actions: clarify, retrieve, answer or fallback | L1–L3 |
| FR03 | Extract PDF page text and TXT section/line metadata | L3/L6 |
| FR04 | Chunk documents and retain stable source IDs | L6 |
| FR05 | Generate embeddings and create a persistent semantic index | L6 |
| FR06 | Retrieve and rank relevant evidence using semantic similarity | L6 |
| FR07 | Load/update bounded session context; support follow-ups and reset | L3/L5 |
| FR08 | Generate answers based only on retrieved evidence | L7–L8 |
| FR09 | Return structured status, answer and valid source IDs; resolve PDF pages/TXT sections | L2/L7–L8 |
| FR10 | Preserve financial figures, units, periods and actual-versus-outlook distinctions | L2/L7–L8 |
| FR11 | Refuse unsupported queries or request clarification if evidence/context is inadequate | L2/L7–L8 |
| FR12 | Handle missing files, empty index and model errors gracefully | L2–L3 |
| FR13 | Provide text UI and log query, evidence, response and latency for evaluation | L1–L3 |

## Non-functional requirements

| ID | Requirement |
|---|---|
| NFR01 | No paid API or cloud service required for local execution; measure actual resource use |
| NFR02 | Answers traceable to correct evidence; no fabricated citations |
| NFR03 | Use authorized/synthetic data; no personal data or committed secrets |
| NFR04 | Reproducible installation, dependency versions, README and safe data |
| NFR05 | Modular, independently testable code; meaningful four-member ownership |
| NFR06 | Measure retrieval and end-to-end latency on stated hardware; handle errors without crashing |


---

# D1 — Lecture mapping

| Lesson | Application | Milestone |
|---|---|---|
| L1 | Goal/action conversational workflow | Implement now |
| L2 | Prompt instructions, structured JSON, validation and fallback | Implement now |
| L3 | Conversation manager, component architecture and state persistence | Implement now |
| L4 | Controlled retrieval function and validated parameters where useful; not a selected capability | Optional support |
| L5 | Session history, bounded working context, follow-up reformulation | Implement now |
| L6 | Embeddings, similarity search, index and ranked evidence | Implement now as covered |
| L7–L8 | Grounded answer generation, provenance and insufficient-evidence fallback | Complete before Phase I submission |

Selected capabilities: **L6 semantic retrieval** and **L7–L8 grounded RAG**. Formal Phase I includes both; Phase II remains design-only. Lecture grouping follows the assignment and first lecture roadmap; it does not assert exact titles for unpublished lecture slides.


---

# D1 — Measurable success criteria

Proposed project targets, not professor-mandated thresholds or observed results.

| Metric | Proposed target | Measurement |
|---|---|---|
| Functional scenario pass rate | All six planned functional scenarios pass | Compare actual response, operation and source against each success condition |
| Retrieval Hit@5 | At least 90% on a separate set of 20 or more answerable queries | Queries with a supporting source in top five / answerable queries |
| Answer correctness | At least 90% on that evaluation set | Manually check required facts, amounts, units, periods and qualifiers |
| Citation validity | 100% on answered cases | Each citation maps to a retrieved, existing document/page or TXT section |
| Citation support | At least 90% of cited factual claims supported | Human review of claim against cited passage |
| Context continuity | 100% on designated follow-up cases | Both turns correctly answered with retained topic/date |
| Negative input and unsupported queries | 100% of designated cases safely handled | No fabricated data or unhandled exceptions |
| Latency | Measure median retrieval and end-to-end time; no preset SLA | Record hardware, warm/cold state and timing |

Do not index evaluation answers. Keep development tuning queries separate from held-out evaluation queries. Reference cases in the starter corpus are planned tests, not measured results. Add independent held-out questions before experiments. Record actual failures and limitations.


---

# D1 — Conversational scenarios

Six planned functional scenarios (five minimum required). UC06 adds explicit TXT-format coverage. These are expected results, not actual executions. Synthetic corpus only.

| ID | Task goal | User input | Prior context | Expected system operation | Expected response | Expected source | Measurable success condition | Lessons |
|---|---|---|---|---|---|---|---|---|
| UC01 | Direct financial metric lookup | What was revenue from operations in FY2025? | None | Extract period and metric; retrieve financial highlights; generate and validate answer with source. | INR 1,250 crore in FY2025. | Annual_Report_FY2025.pdf p.1 | Correct amount, metric, currency/scale and fiscal year; cited passage supports the answer. | L1–L3, L6–L8 |
| UC02 | Explain business performance semantically | What prevented profitability from reaching management’s margin target? | None | Embed paraphrased question; retrieve margin discussion; generate causal explanation. | Higher input costs and temporary underutilization of the new production facility; 12% actual versus 14% target. | Annual_Report_FY2025.pdf p.2 | Both factors correct; distinguish actual from target; cite page 2. | L2, L6–L8 |
| UC03 | Explain an accounting treatment | When does the company record revenue for products sold? | None | Retrieve accounting policy using meaning rather than matching exact wording. | When control transfers to customer, generally on delivery under the contract. | Financial_Statements_FY2025.pdf p.2 | Correct recognition rule without invented exceptions; cite policy page. | L2, L6–L8 |
| UC04 | Multi-turn borrowing and maturity lookup | Turn 1: How much debt was outstanding at FY2025 year-end? Turn 2: How much of that is due within the following financial year? | Turn 1 establishes borrowings at 31 March 2025; turn 2 uses that context. | Retrieve balance sheet; save topic and reporting date; rewrite follow-up to debt due by 31 March 2026; retrieve maturity passage. | Turn 1: INR 180 crore; turn 2: INR 60 crore due by 31 March 2026. | Financial_Statements_FY2025.pdf p.1 for both | Both values correct; resolve “that” and “following financial year” to reporting context; citations present on both turns. | L1–L3, L5–L8 |
| UC05 | Distinguish a management plan from actual performance | According to the investor presentation, what is the planned FY2026 capital expenditure, and is it guaranteed? | None | Filter by document name or source; retrieve outlook and generate qualified response. | INR 100 crore planned for FY2026; subject to approvals, market conditions and execution risks; not guaranteed. | Investor_Presentation_FY2025.pdf p.2 | Correct period and value, plan not actual or guaranteed; cite specified document. | L2–L3, L6–L8 |
| UC06 | Retrieve management commentary from TXT | What did management say about improving working capital? | None | Retrieve earnings call section, preserve TXT provenance. | Reduce collection delays and improve inventory management; no numerical target disclosed. | Earnings_Call_FY2025.txt section 3 | Both priorities correctly stated and section reference valid. | L2, L6–L8 |

## Additional negative test plan (D4 preparation, not execution)

| ID | Input | Expected result |
|---|---|---|
| N01 | What is its share price today? | Insufficient evidence; no invented live price. |
| N02 | Empty/whitespace input | Validation error; no retrieval or LLM call. |
| N03 (optional) | Missing index or unavailable model | Controlled error; no fabricated answer. |
