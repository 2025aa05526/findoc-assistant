"""
app.py — P15 FinDoc Assistant
Entry point. Run this file to start the conversational assistant.

Usage:
    python app.py              # start the chat
    python app.py --build      # rebuild the document index first, then start

Type your question and press Enter.
Special commands:
    reset   — clear conversation history
    history — show past turns
    quit    — exit
"""

import sys
import os
import argparse

# Make sure src/ is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.ingestion import extract_documents          # already implemented by team
from src.retrieval    import build_index            # retrieval.py
from src.conversation import ConversationManager    # conversation.py

# ── Banner ─────────────────────────────────────────────────────────────────────
BANNER = """
╔══════════════════════════════════════════════════════╗
║   FinDoc Assistant — P15                             ║
║   BITS Pilani | Conversational AI | Assignment 1     ║
╠══════════════════════════════════════════════════════╣
║  Ask questions about the financial documents.        ║
║  Commands: reset | history | quit                    ║
╚══════════════════════════════════════════════════════╝
"""


# ── Build or verify the index ──────────────────────────────────────────────────
def setup_index(force_rebuild=False):
    """
    Checks if the index already exists. If not (or if --build flag is used),
    runs ingestion and builds the vector index from scratch.
    """
    index_path = "data/index.json"

    if os.path.exists(index_path) and not force_rebuild:
        print(f"Index found at {index_path}. Using existing index.")
        print("(Run with --build to rebuild it from documents.)\n")
        return

    print("Running document ingestion …")
    page_records = extract_documents(".")
    print(f"Ingested {len(page_records)} document records.\n")

    print("Building vector index (this takes ~1-2 minutes) …")
    build_index(page_records)
    print()


# ── Main chat loop ─────────────────────────────────────────────────────────────
def main():
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="FinDoc Assistant CLI")
    parser.add_argument(
        "--build",
        action="store_true",
        help="Rebuild the document index before starting",
    )
    args = parser.parse_args()

    print(BANNER)

    # Set up the index
    try:
        setup_index(force_rebuild=args.build)
    except Exception as e:
        print(f"Setup error: {e}")
        print("Make sure Ollama is running and documents are in data/documents/")
        sys.exit(1)

    # Create conversation manager
    manager = ConversationManager()

    print("Ready! Ask a question about the financial documents.\n")

    # ── Chat loop ──────────────────────────────────────────────────────────────
    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        # Handle special commands
        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit", "bye"):
            print("Goodbye!")
            break

        if user_input.lower() == "reset":
            print("Assistant:", manager.reset())
            continue

        if user_input.lower() == "history":
            manager.show_history()
            continue

        # Process the question
        print()
        response = manager.process(user_input)
        print(f"Assistant: {response}")
        print()


# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
