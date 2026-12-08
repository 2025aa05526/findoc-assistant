"""
conversation.py — P15 FinDoc Assistant
Manages multi-turn conversation state. Remembers what was said earlier
so follow-up questions like "How much of THAT is due next year?" work.

Covers: L1-L3 (conversation workflow) and L5 (context management)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.retrieval  import search
from src.generator  import generate_answer, format_response

# ── Configuration ──────────────────────────────────────────────────────────────
MAX_HISTORY = 6   # keep last 6 turns in memory (3 user + 3 assistant)
                  # more than this slows down the LLM context window


# ── ConversationManager ────────────────────────────────────────────────────────
class ConversationManager:
    """
    Keeps track of the conversation history and routes each user message
    to the right action: validate → retrieve → generate → respond.
    """

    def __init__(self):
        self.history = []   # list of {"role": "user"/"assistant", "text": "..."}
        self.session_topic = None   # remembers the main topic (e.g. "FY2025 borrowings")

    # ── Add a message to history ───────────────────────────────────────────────
    def _add_to_history(self, role, text):
        self.history.append({"role": role, "text": text})
        # Keep history bounded — drop oldest pairs when limit is reached
        if len(self.history) > MAX_HISTORY:
            self.history = self.history[-MAX_HISTORY:]

    # ── Build a contextualised query for multi-turn follow-ups ────────────────
    def _build_contextual_query(self, user_input):
        """
        If the user says "How much of that is due next year?", we need to
        expand "that" using the conversation history. This simple approach
        appends the previous assistant answer so the retriever has context.
        """
        if not self.history:
            return user_input   # first turn — no context needed

        # Get the last assistant reply
        last_replies = [m["text"] for m in self.history if m["role"] == "assistant"]
        if last_replies:
            # Prepend a short summary of prior context to the new query
            prior = last_replies[-1][:200]   # first 200 chars is enough
            return f"Context from previous answer: {prior}\n\nNew question: {user_input}"

        return user_input

    # ── Validate the user input ────────────────────────────────────────────────
    def _validate(self, user_input):
        """
        Returns an error message string if input is invalid, else None.
        """
        if not user_input or not user_input.strip():
            return "Please type a question."

        if len(user_input.strip()) < 5:
            return "Question is too short. Please provide more detail."

        return None   # input is fine

    # ── Main method: process one user turn ────────────────────────────────────
    def process(self, user_input):
        """
        Takes a user message, runs the full pipeline, returns a response string.
        This is the only method app.py needs to call.

        Pipeline:
          1. Validate input
          2. Build contextual query (adds prior context for follow-ups)
          3. Retrieve relevant chunks (L6)
          4. Generate grounded answer (L7-L8)
          5. Save to history (L5)
          6. Return formatted response
        """
        # Step 1: validate
        error = self._validate(user_input)
        if error:
            return error

        # Step 2: add prior context for multi-turn
        query = self._build_contextual_query(user_input)

        # Step 3: retrieve
        try:
            evidence_chunks = search(query)
        except FileNotFoundError as e:
            return f"Error: {e}"
        except Exception as e:
            return f"Retrieval error: {e}"

        # Step 4: generate answer
        try:
            result = generate_answer(user_input, evidence_chunks)
        except Exception as e:
            return f"Generation error: {e}"

        # Step 5: save to history
        self._add_to_history("user",      user_input)
        self._add_to_history("assistant", result["answer"])

        # Update topic tracker from the user message
        self.session_topic = user_input[:60]

        # Step 6: return
        return format_response(result)

    # ── Reset the conversation ─────────────────────────────────────────────────
    def reset(self):
        """Clears the conversation history. User can type 'reset' to start fresh."""
        self.history       = []
        self.session_topic = None
        return "Conversation reset. Ask me a new question about the financial documents."

    # ── Show conversation history ──────────────────────────────────────────────
    def show_history(self):
        """Prints the saved conversation turns. Useful for debugging."""
        if not self.history:
            print("No conversation history yet.")
            return
        for turn in self.history:
            prefix = "You:       " if turn["role"] == "user" else "Assistant: "
            print(f"{prefix}{turn['text'][:120]}")


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    manager = ConversationManager()

    # Simulate a 2-turn conversation (requires index to be built first)
    q1 = "How much debt was outstanding at FY2025 year-end?"
    print(f"You: {q1}")
    print(f"Assistant: {manager.process(q1)}\n")

    q2 = "How much of that is due within the following financial year?"
    print(f"You: {q2}")
    print(f"Assistant: {manager.process(q2)}")
