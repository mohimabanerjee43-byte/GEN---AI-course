import re
from decimal import Decimal, InvalidOperation


REQUIRED_FIELDS = (
    "order_ids",
    "dates",
    "amounts",
    "product_names",
)


def _normalize_amount(value):
    """Normalize equivalent currency formats for comparison."""

    text = " ".join(str(value).split()).strip()

    currency = None

    currency_patterns = [
        (r"(?i)\b(?:INR|RS)\.?\s*|₹\s*", "INR"),
        (r"(?i)\bUS\$\s*|\bUSD\s*|\$\s*", "USD"),
        (r"(?i)\bEUR\s*|€\s*", "EUR"),
        (r"(?i)\bGBP\s*|£\s*", "GBP"),
    ]

    for pattern, code in currency_patterns:
        if re.search(pattern, text):
            currency = code
            text = re.sub(pattern, "", text)
            break

    # Extract the numeric amount.
    number_match = re.search(
        r"[-+]?\d[\d,]*(?:\.\d+)?",
        text
    )

    if not number_match:
        return text.casefold()

    number_text = number_match.group().replace(",", "")

    try:
        number = Decimal(number_text).normalize()
        normalized_number = format(number, "f")
    except InvalidOperation:
        return text.casefold()

    if currency:
        return f"{currency}:{normalized_number}"

    return normalized_number


def _normalize_values(values, field=None):
    """Convert evidence values into a consistent comparison format."""

    if values is None:
        values = []
    elif not isinstance(values, (list, tuple, set)):
        values = [values]

    normalized = {}

    for value in values:
        if value is None:
            continue

        cleaned = " ".join(str(value).split())

        if not cleaned:
            continue

        if field == "amounts":
            key = _normalize_amount(cleaned)
        else:
            key = cleaned.casefold()

        normalized.setdefault(key, cleaned)

    return normalized


def compare_evidence(message_evidence, document_evidence):
    """
    Compare evidence from a customer message and a document.

    Matching indicates agreement between extracted text only.
    It does not verify document authenticity or factual correctness.
    """

    if not isinstance(message_evidence, dict):
        raise TypeError("message_evidence must be a dictionary")

    if not isinstance(document_evidence, dict):
        raise TypeError("document_evidence must be a dictionary")

    matches = {}
    conflicts = {}
    missing = {}

    for field in REQUIRED_FIELDS:

        message_values = _normalize_values(
            message_evidence.get(field),
            field
        )

        document_values = _normalize_values(
            document_evidence.get(field),
            field
        )

        common = set(message_values) & set(document_values)

        if common:
            matches[field] = [
                message_values[value]
                for value in sorted(common)
            ]

        if message_values and document_values:

            message_only = set(message_values) - set(document_values)
            document_only = set(document_values) - set(message_values)

            if message_only or document_only:
                conflicts[field] = {
                    "message_values": list(message_values.values()),
                    "document_values": list(document_values.values()),
                }

        if not message_values or not document_values:
             missing[field] = {
            "message_missing": not bool(message_values),
            "document_missing": not bool(document_values),
            "message_values": list(message_values.values()),
            "document_values": list(document_values.values()),
        }

    if conflicts:
        status = "conflict"

    elif missing:
        status = (
            "partial_match"
            if matches
            else "insufficient_evidence"
        )

    elif len(matches) == len(REQUIRED_FIELDS):
        status = "full_match"

    elif matches:
        status = "partial_match"

    else:
        status = "insufficient_evidence"

    return {
        "status": status,
        "matches": matches,
        "conflicts": conflicts,
        "missing": missing,
        "requires_clarification": bool(conflicts or missing),
    }


def match_evidence(message_evidence, document_evidence):
    """Compatibility wrapper for existing code."""

    return compare_evidence(
        message_evidence,
        document_evidence
    )