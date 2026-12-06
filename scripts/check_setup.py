"""Check local prerequisites without downloading models or running RAG."""
import importlib
import importlib.metadata as metadata
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES = {
    "pymupdf": "pymupdf", "sentence_transformers": "sentence-transformers",
    "faiss": "faiss-cpu", "numpy": "numpy", "streamlit": "streamlit",
    "pydantic": "pydantic", "requests": "requests", "dotenv": "python-dotenv",
    "pytest": "pytest",
}
EXPECTED = {
    "Annual_Report_FY2025.pdf", "Financial_Statements_FY2025.pdf",
    "Earnings_Call_FY2025.txt", "Investor_Presentation_FY2025.pdf",
    "Risk_Management_Report_FY2025.pdf",
}

def main():
    print("Python:", sys.version.split()[0])
    ok = sys.version_info[:2] == (3, 11)
    if not ok:
        print("FAIL: baseline requires Python 3.11")
    for module, distribution in MODULES.items():
        try:
            importlib.import_module(module)
            print(f"PASS: {distribution} {metadata.version(distribution)}")
        except Exception as exc:
            ok = False
            print(f"FAIL: {distribution}: {type(exc).__name__}: {exc}")
    try:
        with sqlite3.connect(":memory:") as connection:
            connection.execute("CREATE TABLE smoke (id INTEGER)")
            connection.execute("INSERT INTO smoke VALUES (1)")
            assert connection.execute("SELECT id FROM smoke").fetchone() == (1,)
        print("PASS: SQLite", sqlite3.sqlite_version)
    except Exception as exc:
        ok = False
        print(f"FAIL: SQLite: {exc}")
    found = {p.name for p in (ROOT / "data/documents").glob("*") if p.is_file() and p.stat().st_size > 0}
    missing = EXPECTED - found
    if missing:
        print("FAIL: Missing or empty files:", sorted(missing))
        ok = False
    else:
        print("PASS: Five expected nonempty source files present")
    print("Setup:", "PASS" if ok else "FAIL")
    print("Model download, PDF parsing, retrieval and RAG are not tested here.")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
