import json
import time
import urllib.error
import urllib.request
import os
from decimal import Decimal, InvalidOperation

import boto3
from boto3.dynamodb.conditions import Key


dynamodb = boto3.resource("dynamodb")
merchant_table = dynamodb.Table("Merchant")
transaction_table = dynamodb.Table("Transaction")

APPROVED = "Approved."
INSUFFICIENT_FUNDS = "Declined - Insufficient Funds."
INVALID_MERCHANT = "Declined - Invalid Merchant Credentials."
BANK_NOT_AVAILABLE = "Error - Bank Not Available."
BANK_NOT_SUPPORTED = "Error - Bank Not Supported."
INVALID_BANK_OR_CARD = "Declined - Invalid Bank or Card Information."

BANK_CONFIG = {
    "Jeffs Bank": {
        "url": os.environ.get("JEFFS_BANK_URL"),
        "cch_name": os.environ.get("JEFFS_BANK_CCH_NAME"),
        "cch_token": os.environ.get("JEFFS_BANK_CCH_TOKEN"),
    },
    "Tophers Bank": {
        "url": os.environ.get("TOPHERS_BANK_URL"),
        "cch_name": os.environ.get("TOPHERS_BANK_CCH_NAME"),
        "cch_token": os.environ.get("TOPHERS_BANK_CCH_TOKEN"),
    },
    "Wild West Bank": {
        "url": os.environ.get("WILD_WEST_BANK_URL"),
        "cch_name": os.environ.get("WILD_WEST_BANK_CCH_NAME"),
        "cch_token": os.environ.get("WILD_WEST_BANK_CCH_TOKEN"),
    },
    "CaliBear Bank": {
        "url": os.environ.get("CALIBEAR_BANK_URL"),
        "clearinghouse_id": os.environ.get("CALIBEAR_CLEARINGHOUSE_ID"),
        "api_key": os.environ.get("CALIBEAR_API_KEY"),
    },
    "Josephs Bank": {
        "url": os.environ.get("JOSEPHS_BANK_URL"),
        "cch_name": os.environ.get("JOSEPHS_BANK_CCH_NAME"),
        "cch_token": os.environ.get("JOSEPHS_BANK_CCH_TOKEN"),
    },
    "Corbin Bank": {
        "url": os.environ.get("CORBIN_BANK_URL"),
        "username": os.environ.get("CORBIN_BANK_USERNAME"),
        "password": os.environ.get("CORBIN_BANK_PASSWORD"),
    },
}


BANK_ALIASES = {
    "jeffs bank": "Jeffs Bank",
    "jeff's bank": "Jeffs Bank",
    "topher bank": "Tophers Bank",
    "tophers bank": "Tophers Bank",
    "topher's bank": "Tophers Bank",
    "wild west bank": "Wild West Bank",
    "calibear bank": "CaliBear Bank",
    "calibear credit union": "CaliBear Bank",
    "calibear": "CaliBear Bank",
    "josephs bank": "Josephs Bank",
    "joseph's bank": "Josephs Bank",
    "jank bank": "Josephs Bank",
    "jankbank": "Josephs Bank",
    "corbin": "Corbin Bank",
    "corbin bank": "Corbin Bank",
}

JOSEPH_ACCOUNT_NUMBERS = {
    "4111111111111042": "ACCT100042",
    "4111111111111038": "ACCT100038",
    "4111111111111010": "ACCT100010",
    "4111111111111020": "ACCT100020",
    "4111111111111015": "ACCT100015",
    "4111111111111039": "ACCT100039",
    "4111111111111025": "ACCT100025",
    "4111111111111003": "ACCT100003",
    "4111111111111047": "ACCT100047",
    "4111111111111004": "ACCT100004",
    "4111111111111032": "ACCT100032",
    "4111111111111037": "ACCT100037",
    "4111111111111033": "ACCT100033",
    "4111111111111045": "ACCT100045",
    "4111111111111031": "ACCT100031",
    "4111111111111011": "ACCT100011",
    "4111111111111044": "ACCT100044",
    "4111111111111028": "ACCT100028",
    "4111111111111035": "ACCT100035",
    "4111111111111007": "ACCT100007",
    "4111111111111024": "ACCT100024",
    "4111111111111005": "ACCT100005",
    "4111111111111009": "ACCT100009",
    "4111111111111008": "ACCT100008",
    "4111111111111014": "ACCT100014",
    "4111111111111023": "ACCT100023",
    "4111111111111036": "ACCT100036",
    "4111111111111018": "ACCT100018",
    "4111111111111006": "ACCT100006",
    "4111111111111030": "ACCT100030",
    "4111111111111026": "ACCT100026",
    "4111111111111012": "ACCT100012",
    "4111111111111002": "ACCT100002",
    "4111111111111048": "ACCT100048",
    "4111111111111016": "ACCT100016",
    "4111111111111043": "ACCT100043",
    "4111111111111040": "ACCT100040",
    "4111111111111013": "ACCT100013",
    "4111111111111022": "ACCT100022",
    "4111111111111027": "ACCT100027",
    "4111111111111046": "ACCT100046",
    "4111111111111029": "ACCT100029",
    "4111111111111019": "ACCT100019",
    "4111111111111049": "ACCT100049",
    "4111111111111050": "ACCT100050",
    "4111111111111041": "ACCT100041",
    "4111111111111001": "ACCT100001",
    "4111111111111017": "ACCT100017",
    "4111111111111034": "ACCT100034",
    "4111111111111021": "ACCT100021",
}


def lambda_handler(event, context):
    data = parse_event(event)
    bank_name = normalize_bank_name(data.get("bank"))

    if bank_name not in BANK_CONFIG:
        write_transaction_log(data, bank_name or "Unknown", BANK_NOT_SUPPORTED)
        return text_response(BANK_NOT_SUPPORTED)

    if not merchant_is_valid(data):
        write_transaction_log(data, bank_name, INVALID_MERCHANT)
        return text_response(INVALID_MERCHANT)

    request_data = build_bank_request(bank_name, data)
    if request_data is None:
        write_transaction_log(data, bank_name, INVALID_BANK_OR_CARD)
        return text_response(INVALID_BANK_OR_CARD)

    status_code, raw_body = call_bank_with_retry(
        request_data["url"],
        request_data["headers"],
        request_data["payload"],
    )

    final_message = normalize_bank_response(bank_name, status_code, raw_body)
    write_transaction_log(data, bank_name, final_message)
    return text_response(final_message)


def parse_event(event):
    if isinstance(event, dict):
        body = event.get("body")
        if isinstance(body, str) and body.strip():
            try:
                return json.loads(body)
            except json.JSONDecodeError:
                return {}
        if isinstance(body, dict):
            return body
        if all(key in event for key in ("bank", "merchant_name", "merchant_token")):
            return event
    return {}


def normalize_bank_name(value):
    bank = str(value or "").strip()
    return BANK_ALIASES.get(bank.lower(), bank)


def merchant_is_valid(data):
    merchant_name = str(data.get("merchant_name") or "").strip()
    merchant_token = str(data.get("merchant_token") or "").strip()

    if not merchant_name or not merchant_token:
        return False

    try:
        response = merchant_table.query(KeyConditionExpression=Key("Name").eq(merchant_name))
        return any(str(item.get("Token") or "").strip() == merchant_token for item in response.get("Items", []))
    except Exception as error:
        print(f"MERCHANT VALIDATION ERROR: {error}")
        return False


def build_bank_request(bank_name, data):
    cfg = BANK_CONFIG[bank_name]
    clean_cc = clean_card_number(data.get("cc_number"))
    amount = normalize_amount(data.get("amount"))
    card_type = str(data.get("card_type") or "").strip().lower()
    transaction_type = "deposit" if card_type == "deposit" else "withdrawal"
    bank_card_type = "debit" if card_type == "deposit" else card_type

    if not clean_cc or amount is None or bank_card_type not in ("debit", "credit"):
        return None

    if bank_name == "Jeffs Bank":
        return {
            "url": cfg["url"],
            "headers": {"Content-Type": "application/json"},
            "payload": {
                "cch_name": cfg["cch_name"],
                "cch_token": cfg["cch_token"],
                "card_holder": str(data.get("card_holder") or ""),
                "card_num": clean_cc,
                "exp_date": str(data.get("exp_date") or ""),
                "cvv": str(data.get("cvv") or ""),
                "card_zip": str(data.get("card_zip") or ""),
                "txn_type": "deposit" if card_type == "deposit" else bank_card_type,
                "merchant": str(data.get("merchant_name") or ""),
                "amount": str(amount),
                "timestamp": str(data.get("timestamp") or ""),
            },
        }

    if bank_name == "Tophers Bank":
        withdrawal = False if card_type == "deposit" else bank_card_type == "debit"
        return {
            "url": cfg["url"],
            "headers": {"Content-Type": "application/json"},
            "payload": {
                "cch_name": cfg["cch_name"],
                "cch_token": cfg["cch_token"],
                "card_number": clean_cc,
                "cvv": str(data.get("cvv") or ""),
                "exp_date": str(data.get("exp_date") or ""),
                "amount": float(amount),
                "transaction_type": bank_card_type,
                "merchant_name": str(data.get("merchant_name") or ""),
                "withdrawal": withdrawal,
            },
        }

    if bank_name == "Wild West Bank":
        return {
            "url": cfg["url"],
            "headers": {"Content-Type": "application/json"},
            "payload": {
                "cch_name": cfg["cch_name"],
                "cch_token": cfg["cch_token"],
                "account_holder_name": str(data.get("card_holder") or ""),
                "account_number": clean_cc,
                "transaction_type": transaction_type,
                "card_type": bank_card_type,
                "amount": str(amount),
            },
        }

    if bank_name == "CaliBear Bank":
        return {
            "url": cfg["url"],
            "headers": {
                "Content-Type": "application/json",
                "x-api-key": cfg["api_key"],
            },
            "payload": {
                "clearinghouse_id": cfg["clearinghouse_id"],
                "card_number": clean_cc,
                "amount": float(amount),
                "transaction_type": transaction_type,
                "merchant_name": str(data.get("merchant_name") or ""),
            },
        }

    if bank_name == "Josephs Bank":
        account_num = JOSEPH_ACCOUNT_NUMBERS.get(clean_cc, clean_cc)
        return {
            "url": cfg["url"],
            "headers": {"Content-Type": "application/json"},
            "payload": {
                "cch_name": cfg["cch_name"],
                "cch_token": cfg["cch_token"],
                "account_num": account_num,
                "card_num": clean_cc,
                "exp_date": str(data.get("exp_date") or ""),
                "cvv": str(data.get("cvv") or ""),
                "amount": str(amount),
                "type": "deposit" if card_type == "deposit" else bank_card_type,
                "merchant": str(data.get("merchant_name") or ""),
            },
        }

    if bank_name == "Corbin Bank":
        return {
            "url": cfg["url"],
            "headers": {
                "Content-Type": "application/json",
                "username": cfg["username"],
                "password": cfg["password"],
            },
            "payload": {
                "account_num": clean_cc,
                "cvv": str(data.get("cvv") or ""),
                "exp_date": str(data.get("exp_date") or ""),
                "amount": str(amount),
                "transaction_type": transaction_type,
                "card_type": bank_card_type,
            },
        }

    return None


def clean_card_number(value):
    return str(value or "").replace(" ", "").replace("-", "").strip()


def normalize_amount(value):
    try:
        amount = Decimal(str(value).strip())
        if amount <= 0:
            return None
        return amount.quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError, TypeError):
        return None


def call_bank_with_retry(url, headers, payload):
    delays = [0, 1, 2]

    for attempt, delay in enumerate(delays, start=1):
        if delay:
            time.sleep(delay)

        request = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=4) as response:
                return response.getcode(), response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            try:
                return error.code, error.read().decode("utf-8")
            except Exception:
                return error.code, ""
        except Exception as error:
            print(f"BANK CALL ATTEMPT {attempt} FAILED: {error}")

    return None, ""


def normalize_bank_response(bank_name, status_code, raw_body):
    if status_code is None or status_code >= 500:
        return BANK_NOT_AVAILABLE

    text = str(raw_body or "")
    parsed = parse_json(text)
    message = extract_message(parsed, text)
    lowered = message.lower()

    if status_code in (400, 404, 422):
        return INVALID_BANK_OR_CARD

    if status_code == 401:
        return BANK_NOT_AVAILABLE

    if bank_name == "Jeffs Bank":
        if "accepted" in lowered:
            return APPROVED
        if "insufficient" in lowered or "credit limit" in lowered:
            return INSUFFICIENT_FUNDS
        return INVALID_BANK_OR_CARD

    if bank_name == "Tophers Bank":
        outcome = str(parsed.get("outcome") or "").lower() if isinstance(parsed, dict) else ""
        if outcome == "accepted":
            return APPROVED
        if "insufficient" in lowered or "credit limit" in lowered or "overdrawn" in lowered:
            return INSUFFICIENT_FUNDS
        return INVALID_BANK_OR_CARD

    if bank_name == "Wild West Bank":
        if "successful" in lowered:
            return APPROVED
        if "insufficient" in lowered or "credit limit" in lowered:
            return INSUFFICIENT_FUNDS
        if "calculated, but did not go through" in lowered or "error occurred" in lowered:
            return BANK_NOT_AVAILABLE
        return INVALID_BANK_OR_CARD

    if bank_name == "CaliBear Bank":
        if "approved" in lowered:
            return APPROVED
        if "insufficient" in lowered or "credit_limit" in lowered or "daily_limit" in lowered or "overdrawn" in lowered:
            return INSUFFICIENT_FUNDS
        if status_code == 403:
            return INSUFFICIENT_FUNDS
        return INVALID_BANK_OR_CARD

    if bank_name == "Josephs Bank":
        if status_code == 200:
            return APPROVED
        if status_code == 403 or "insufficient" in lowered:
            return INSUFFICIENT_FUNDS
        return INVALID_BANK_OR_CARD

    if bank_name == "Corbin Bank":
        if status_code == 202 or "transaction accepted" in lowered:
            return APPROVED
        if status_code == 402 or "insufficient funds" in lowered:
            return INSUFFICIENT_FUNDS
        if status_code in (400, 404, 502) or "card information does not match" in lowered or "account not found" in lowered or "account is not active" in lowered:
            return INVALID_BANK_OR_CARD
        if status_code == 401:
            return BANK_NOT_AVAILABLE
        return INVALID_BANK_OR_CARD

    return BANK_NOT_SUPPORTED


def parse_json(value):
    try:
        return json.loads(value)
    except Exception:
        return {}


def extract_message(parsed, fallback):
    if isinstance(parsed, dict):
        body = parsed.get("body")
        if body is not None:
            nested = parse_json(body)
            if isinstance(nested, dict):
                return str(nested.get("message") or body)
            return str(body)
        return str(parsed.get("message") or fallback)
    return str(fallback)


def write_transaction_log(data, bank_name, result):
    merchant_name = str(data.get("merchant_name") or "Unknown")
    account_number = clean_card_number(data.get("cc_number"))
    timestamp = str(data.get("timestamp") or int(time.time()))
    last4 = account_number[-4:] if account_number else "0000"

    item = {
        "MerchantName": merchant_name,
        "TransactionId": f"{merchant_name}-{timestamp}-{last4}",
        "BankName": str(bank_name or "Unknown"),
        "Last4": last4,
        "Amount": str(data.get("amount") or "0"),
        "DateTime": timestamp,
        "Status": result,
    }

    try:
        transaction_table.put_item(Item=item)
    except Exception as error:
        print(f"LOG WRITE ERROR: {error}")


def text_response(message):
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "text/plain"},
        "body": message,
    }