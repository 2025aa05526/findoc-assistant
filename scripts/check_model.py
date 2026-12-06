
import json
import time

from src.model import OllamaClient, ModelError


def main():

    client = OllamaClient()

    print(f"Model: {client.model}")
    print(f"Server: {client.base_url}")

    messages = [
        {
            "role": "system",
            "content": (
                "You are a financial education assistant. "
                "Provide concise and accurate explanations."
            )
        },
        {
            "role": "user",
            "content": (
                "Explain revenue, operating profit and net profit "
                "in three concise points."
            )
        }
    ]

    print("\n--- Test 1: Normal response ---")
    print("Question:", messages[-1]["content"])

    start = time.perf_counter()

    try:
        answer = client.chat(messages)

        print("Response:")
        print(answer)

        print(f"Latency: {time.perf_counter() - start:.2f} seconds")
        print("Text response: PASS")

        print("\n--- Test 2: Structured JSON response ---")

        messages = [
            {
                "role": "system",
                "content": (
                    "Return only a JSON object containing three "
                    "string fields: revenue, operating_profit "
                    "and net_profit."
                )
            },
            {
                "role": "user",
                "content": "Define the three financial terms."
            }
        ]

        start = time.perf_counter()

        answer = client.chat(
            messages,
            response_format="json",
            temperature=0
        )

        parsed = json.loads(answer)

        required_fields = [
            "revenue",
            "operating_profit",
            "net_profit"
        ]

        if not isinstance(parsed, dict) or not all(
            isinstance(parsed.get(field), str)
            and parsed[field].strip()
            for field in required_fields
        ):
            raise ValueError("Invalid structured response.")

        print(json.dumps(parsed, indent=2))
        print(f"Latency: {time.perf_counter() - start:.2f} seconds")
        print("Structured response: PASS")
        print("\nModel verification: PASS")

    except (ModelError, ValueError) as exc:
        print(f"Model verification: FAIL - {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
