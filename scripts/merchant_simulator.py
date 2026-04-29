import json
import os
import random
import time
import urllib.error
import urllib.request

API_URL = os.environ.get("API_URL", "https://example.com/api")

MERCHANTS = [
    {
        "merchant_name": os.environ.get("TEST_MERCHANT_NAME", "Example Merchant"),
        "merchant_token": os.environ.get("TEST_MERCHANT_TOKEN", "example-token"),
    }
]

TRANSACTIONS = [
    {
        "bank": "JankBank",
        "card_holder": "Test User",
        "cc_number": "4111111111111111",
        "card_type": "debit",
        "cvv": "123",
        "exp_date": "04/28",
        "card_zip": "84001",
    },
    {
        "bank": "Jeffs Bank",
        "card_holder": "Test User",
        "cc_number": "4000000000000002",
        "card_type": "debit",
        "cvv": "123",
        "exp_date": "10/27",
        "card_zip": "84790",
    },
    {
        "bank": "CaliBear",
        "card_holder": "Test User",
        "cc_number": "5555555555554444",
        "card_type": "debit",
        "cvv": "123",
        "exp_date": "12/29",
        "card_zip": "00000",
    },
]

TOTAL_TRANSACTIONS = int(os.environ.get("TOTAL_TRANSACTIONS", "25"))


def send_transaction(payload):
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            return response.read().decode("utf-8").strip()
    except urllib.error.HTTPError as error:
        return f"HTTP {error.code}: {error.read().decode('utf-8', errors='replace')}"
    except Exception as error:
        return f"ERROR: {error}"


def build_payload(index):
    merchant = random.choice(MERCHANTS)
    txn = random.choice(TRANSACTIONS)
    amount = round(random.uniform(1.00, 150.00), 2)

    payload = {
        "bank": txn["bank"],
        "merchant_name": merchant["merchant_name"],
        "merchant_token": merchant["merchant_token"],
        "card_holder": txn["card_holder"],
        "cc_number": txn["cc_number"],
        "card_type": txn["card_type"],
        "cvv": txn["cvv"],
        "exp_date": txn["exp_date"],
        "amount": f"{amount:.2f}",
        "card_zip": txn["card_zip"],
        "timestamp": f"2026-04-24T12:{index % 60:02d}:{(index * 3) % 60:02d}Z",
    }
    return payload


def main():
    approved = 0
    other = 0

    for i in range(TOTAL_TRANSACTIONS):
        payload = build_payload(i)
        result = send_transaction(payload)

        if result == "Approved.":
            approved += 1
        else:
            other += 1

        print(f"{i + 1}/{TOTAL_TRANSACTIONS} -> {payload['bank']} -> {result}")
        time.sleep(0.1)

    print()
    print(f"Approved: {approved}")
    print(f"Other: {other}")
    print(f"Total: {TOTAL_TRANSACTIONS}")


if __name__ == "__main__":
    main()
