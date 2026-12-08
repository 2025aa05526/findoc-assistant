"""
retrieval.py — P15 FinDoc Assistant
Builds a simple vector index from document chunks and finds the most
relevant chunks for a user question using cosine similarity.

Selected capability: L6 Semantic Retrieval
"""

import os
import json
import math
import requests

# ── Configuration ──────────────────────────────────────────────────────────────
OLLAMA_URL   = "http://127.0.0.1:11434"
EMBED_MODEL  = "nomic-embed-text"   # small, free, local embedding model
INDEX_FILE   = "data/index.json"    # where we save our vector index
CHUNK_SIZE   = 200                  # words per chunk
CHUNK_OVERLAP = 40                  # words shared between neighbouring chunks
TOP_K        = 4                    # how many chunks to return per query


# ── Step 1: Split a document's text into overlapping chunks ───────────────────
def chunk_text(doc_id, text, source_label):
    """
    Splits text into small overlapping passages so the retriever can find
    the most relevant part instead of searching the whole document.
    """
    words  = text.split()
    chunks = []
    start  = 0
    idx    = 0

    while start < len(words):
        end        = min(start + CHUNK_SIZE, len(words))
        chunk_text = " ".join(words[start:end])
        chunks.append({
            "chunk_id": f"{doc_id}_chunk_{idx}",
            "doc_id":   doc_id,
            "source":   source_label,
            "text":     chunk_text,
        })
        idx   += 1
        start += CHUNK_SIZE - CHUNK_OVERLAP  # overlap keeps context at boundaries

    return chunks


# ── Step 2: Get an embedding vector from Ollama ────────────────────────────────
def get_embedding(text):
    """
    Calls the local Ollama server to convert text into a list of numbers
    (embedding vector). Similar texts produce similar vectors.
    """
    response = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["embedding"]


# ── Step 3: Cosine similarity — how similar are two vectors? ──────────────────
def cosine_similarity(vec_a, vec_b):
    """
    Returns a score between -1 and 1.
    1.0 = identical meaning, 0.0 = unrelated, -1.0 = opposite meaning.
    """
    dot   = sum(a * b for a, b in zip(vec_a, vec_b))
    mag_a = math.sqrt(sum(a * a for a in vec_a))
    mag_b = math.sqrt(sum(b * b for b in vec_b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


# ── Step 4: Build the index from ingested documents ───────────────────────────
def build_index(page_records):
    """
    Takes the list of PageRecord dicts from ingestion.py,
    chunks them, embeds each chunk, and saves everything to INDEX_FILE.

    Call this once after ingestion — it may take a minute or two.
    """
    print("Building vector index …")
    all_chunks = []

    for record in page_records:
        doc_id = getattr(record, "document_id", None) or getattr(record, "doc_id", "unknown")
        text = getattr(record, "text", "")
        source = getattr(record, "source", None) or doc_id

        if not text.strip():
            continue

        chunks = chunk_text(doc_id, text, source)
        for chunk in chunks:
            print(f"  Embedding chunk {chunk['chunk_id']} …")
            chunk["embedding"] = get_embedding(chunk["text"])
            all_chunks.append(chunk)

    # Save to disk so we don't have to re-embed every time
    os.makedirs(os.path.dirname(INDEX_FILE), exist_ok=True)
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, indent=2)

    print(f"Index built: {len(all_chunks)} chunks saved to {INDEX_FILE}")
    return all_chunks


# ── Step 5: Load the saved index from disk ────────────────────────────────────
def load_index():
    """Loads the previously built index from the JSON file."""
    if not os.path.exists(INDEX_FILE):
        raise FileNotFoundError(
            f"Index not found at {INDEX_FILE}. "
            "Run build_index() first."
        )
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# ── Step 6: Search — find the most relevant chunks for a question ─────────────
def search(query, top_k=TOP_K):
    """
    Embeds the user's question and finds the TOP_K most similar chunks
    from the index. Returns a list of dicts with text and source info.
    """
    index = load_index()

    if not index:
        return []

    query_embedding = get_embedding(query)

    # Score every chunk against the query
    scored = []
    for chunk in index:
        score = cosine_similarity(query_embedding, chunk["embedding"])
        scored.append({
            "chunk_id": chunk["chunk_id"],
            "doc_id":   chunk["doc_id"],
            "source":   chunk["source"],
            "text":     chunk["text"],
            "score":    round(score, 4),
        })

    # Sort by score descending, return top K
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # To test: first build the index, then search
    # from src.ingestion import extract_documents
    # records = extract_documents()
    # build_index(records)

    results = search("What was the revenue from operations in FY2025?")
    for r in results:
        print(f"\n[{r['source']}]  score={r['score']}")
        print(r["text"][:200])
