"""
generator.py — P15 FinDoc Assistant
Takes retrieved chunks and a user question, builds a prompt, calls the
local LLM, and returns a grounded answer with source citations.

Selected capability: L7-L8 Grounded RAG
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.model import OllamaClient  # the model.py client your team already wrote

# ── Configuration ──────────────────────────────────────────────────────────────
MAX_EVIDENCE_CHARS = 3000   # limit context sent to the LLM to avoid timeouts


# ── Build the RAG prompt ───────────────────────────────────────────────────────
def build_prompt(question, evidence_chunks):
    """
    Puts together a system instruction and the retrieved evidence into a
    single prompt for the LLM. The instruction tells the model to only use
    the provided text — this is what prevents hallucination.
    """
    system_instruction = (
        "You are a financial document assistant. "
        "Answer the user's question using ONLY the evidence provided below. "
        "If the evidence does not contain enough information, say: "
        "'I could not find enough information in the documents to answer this.' "
        "Always end your answer with a 'Sources:' line listing the document names you used."
    )

    # Build the evidence block
    evidence_text = ""
    for i, chunk in enumerate(evidence_chunks, start=1):
        evidence_text += f"\n[Evidence {i} — {chunk['source']}]\n{chunk['text']}\n"

    # Trim if too long (keeps things fast on local hardware)
    if len(evidence_text) > MAX_EVIDENCE_CHARS:
        evidence_text = evidence_text[:MAX_EVIDENCE_CHARS] + "\n… [trimmed]"

    user_message = (
        f"Evidence from financial documents:\n"
        f"{evidence_text}\n"
        f"---\n"
        f"Question: {question}\n"
        f"Answer:"
    )

    return system_instruction, user_message


# ── Main generate function ─────────────────────────────────────────────────────
def generate_answer(question, evidence_chunks):
    """
    Given a question and a list of retrieved chunks, generates a grounded
    answer using the local Ollama LLM.

    Returns a dict with:
      - answer: the text answer
      - sources: list of source labels used
      - status: "answered" or "insufficient_evidence"
    """
    # If no evidence was found, return a safe fallback immediately
    if not evidence_chunks:
        return {
            "answer":  "I could not find relevant information in the documents to answer this question.",
            "sources": [],
            "status":  "insufficient_evidence",
        }

    system_msg, user_msg = build_prompt(question, evidence_chunks)

    # Call the LLM via model.py
    client = OllamaClient()
    raw_answer = client.chat(messages=[{"role": "system", "content": system_msg}, {"role": "user", "content": user_msg}])

    # Collect unique sources from the evidence chunks
    sources = list(dict.fromkeys(c["source"] for c in evidence_chunks))

    # Simple check: if model says it couldn't find info, mark accordingly
    insufficient_phrases = [
        "could not find",
        "not enough information",
        "not mentioned",
        "no information",
    ]
    lower_answer = raw_answer.lower()
    status = "insufficient_evidence" if any(p in lower_answer for p in insufficient_phrases) else "answered"

    return {
        "answer":  raw_answer.strip(),
        "sources": sources,
        "status":  status,
    }


# ── Format the final response for display ─────────────────────────────────────
def format_response(result):
    """
    Converts the result dict into a readable string for printing in the CLI.
    """
    text = result["answer"]
    if result["sources"]:
        text += "\n\nSources: " + ", ".join(result["sources"])
    return text


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Fake evidence for testing without running the full pipeline
    fake_chunks = [
        {
            "source": "Annual_Report_FY2025.pdf p.1",
            "text":   "Revenue from operations for FY2025 was INR 1,250 crore, "
                      "compared to INR 1,100 crore in FY2024.",
            "score":  0.92,
        }
    ]
    result = generate_answer("What was the revenue from operations in FY2025?", fake_chunks)
    print(format_response(result))
