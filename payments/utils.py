import re
from decimal import Decimal, ROUND_HALF_UP

ECOCASH_REGEX = re.compile(
    r"You have received\s+USD(?P<amount>[0-9.]+)\s+from\s+(?P<sender>.+?)\.Approval Code:(?P<code>[A-Z0-9.]+)",
    re.IGNORECASE
)

# def parse_ecocash_sms(sms_text):
#     match = ECOCASH_REGEX.search(sms_text)
#     if not match:
#         return None

#     return {
#     "approval_code": match.group("Code").strip(),
#     "amount": normalize_amount(match.group("amount")),
#     "sender": match.group("sender").strip(),
# }

def parse_transaction(message: str) -> dict | None:
    result = {}

    # 1. Currency + Amount (e.g. USD0.5)
    amount_match = re.search(r"You have received\s+(.*?)\s+from\s+", message)
    if not amount_match:
        return None

    raw_amount = amount_match.group(1)

    # Strip currency and normalize to 2 decimal places
    num_match = re.search(r"([0-9]+(?:\.[0-9]+)?)", raw_amount)
    if not num_match:
        return None

    amount = (
        Decimal(num_match.group(1))
        .quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
    )

    result["amount"] = str(amount)

    # Sender
    sender_match = re.search(r"from\s+(.*?)\.\s+Approval Code:", message)
    if not sender_match:
        return None
    result["sender"] = sender_match.group(1)

    # Approval Code
    approval_match = re.search(r"Approval Code:(.*?)\. New balance is", message)
    if not approval_match:
        return None
    result["approval_code"] = approval_match.group(1)

    return result



def normalize_amount(value):
    return Decimal(value).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
