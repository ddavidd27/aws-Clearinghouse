import json
import os
import sys
import urllib.error
import urllib.request

STAGING_URL = os.environ.get("STAGING_URL", "https://example.com/staging/")
MERCHANT_NAME = os.environ.get("TEST_MERCHANT_NAME", "Example Merchant")
MERCHANT_TOKEN = os.environ.get("TEST_MERCHANT_TOKEN", "example-token")


tests = [
    {
        "name": "approved transaction",
        "payload": {
            "bank": "JankBank",
            "merchant_name": MERCHANT_NAME,
            "merchant_token": MERCHANT_TOKEN,
            "card_holder": "Test User",
            "cc_number": "4111111111111111",
            "card_type": "debit",
            "cvv": "123",
            "exp_date": "04/28",
            "amount": "1.00",
            "card_zip": "84001",
            "timestamp": "2026-04-24T00:15:00Z",
        },
        "expected_any": ["Approved.", "Declined - Insufficient Funds."],
    },
    {
        "name": "invalid merchant",
        "payload": {
            "bank": "JankBank",
            "merchant_name": MERCHANT_NAME,
            "merchant_token": "BADTOKEN",
            "card_holder": "Test User",
            "cc_number": "4111111111111111",
            "card_type": "debit",
            "cvv": "123",
            "exp_date": "04/28",
            "amount": "1.00",
            "card_zip": "84001",
            "timestamp": "2026-04-24T00:16:00Z",
        },
        "expected": "Declined - Invalid Merchant Credentials.",
    },
    {
        "name": "invalid bank information",
        "payload": {
            "bank": "corbin",
            "merchant_name": MERCHANT_NAME,
            "merchant_token": MERCHANT_TOKEN,
            "card_holder": "Test User",
            "cc_number": "4000000000000002",
            "card_type": "debit",
            "cvv": "123",
            "exp_date": "05/28",
            "amount": "1.00",
            "card_zip": "32301",
            "timestamp": "2026-04-24T00:17:00Z",
        },
        "expected": "Declined - Invalid Bank or Card Information.",
    },
    {
        "name": "unsupported bank",
        "payload": {
            "bank": "Fake Bank",
            "merchant_name": MERCHANT_NAME,
            "merchant_token": MERCHANT_TOKEN,
            "card_holder": "Test User",
            "cc_number": "1234567890123456",
            "card_type": "debit",
            "cvv": "123",
            "exp_date": "01/30",
            "amount": "1.00",
            "card_zip": "00000",
            "timestamp": "2026-04-24T00:18:00Z",
        },
        "expected": "Error - Bank Not Supported.",
    },
    {
        "name": "missing merchant token",
        "payload": {
            "bank": "JankBank",
            "merchant_name": MERCHANT_NAME,
            "card_holder": "Test User",
            "cc_number": "4111111111111111",
            "card_type": "debit",
            "cvv": "123",
            "exp_date": "04/28",
            "amount": "1.00",
            "card_zip": "84001",
            "timestamp": "2026-04-24T00:19:00Z",
        },
        "expected": "Declined - Invalid Merchant Credentials.",
    },
    {
        "name": "empty payload",
        "payload": {},
        "expected": "Error - Bank Not Supported.",
    },
]


def post_json(url, payload):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=20) as response:
        return response.read().decode("utf-8").strip()


failed = False

for test in tests:
    try:
        result = post_json(STAGING_URL, test["payload"])

        expected = test.get("expected")
        expected_any = test.get("expected_any")

        if expected_any:
            passed = result in expected_any
            expected_text = " or ".join(expected_any)
        else:
            passed = result == expected
            expected_text = expected

        if not passed:
            failed = True
            print(f"FAIL: {test['name']}")
            print(f"  expected: {expected_text}")
            print(f"  got:      {result}")
        else:
            print(f"PASS: {test['name']}")
    except urllib.error.HTTPError as error:
        failed = True
        body = error.read().decode("utf-8", errors="replace")
        print(f"ERROR: {test['name']}")
        print(f"  HTTP {error.code}")
        print(f"  body: {body}")
    except Exception as error:
        failed = True
        print(f"ERROR: {test['name']}")
        print(f"  {error}")

if failed:
    sys.exit(1)
