
from collections import Counter
from pathlib import Path
import time

from src.ingestion import extract_documents, IngestionError


def main():

    root = Path(__file__).resolve().parents[1]

    print("FinDoc Assistant - Document Ingestion")
    print("=" * 60)

    start = time.perf_counter()

    try:
        records = extract_documents(root)

    except IngestionError as exc:

        print(f"Ingestion: FAIL - {exc}")
        raise SystemExit(1)

    elapsed = time.perf_counter() - start

    document_counts = Counter(
        record.document_id for record in records
    )

    format_counts = Counter(
        record.format for record in records
    )

    for record in records:

        print("\n" + "=" * 60)
        print(f"Document ID: {record.document_id}")
        print(f"Filename: {record.filename}")
        print(f"Format: {record.format}")

        if record.format == "pdf":

            print(f"Page: {record.page}")

        else:

            print(f"Section: {record.section}")
            print(
                f"Lines: {record.line_start}"
                f"-{record.line_end}"
            )

        print(f"Characters: {len(record.text)}")
        print("\nExtracted text:")
        print(record.text)

    print("\n" + "=" * 60)
    print("INGESTION SUMMARY")
    print("=" * 60)

    print(f"Documents processed: {len(document_counts)}")
    print(f"Total records: {len(records)}")
    print(f"PDF records: {format_counts['pdf']}")
    print(f"TXT records: {format_counts['txt']}")

    print("\nRecords per document:")

    for document_id, count in document_counts.items():
        print(f"{document_id}: {count}")

    print(
        f"\nTotal characters: "
        f"{sum(len(record.text) for record in records)}"
    )

    print(f"Extraction latency: {elapsed:.4f} seconds")
    print("Ingestion: PASS")


if __name__ == "__main__":
    main()
