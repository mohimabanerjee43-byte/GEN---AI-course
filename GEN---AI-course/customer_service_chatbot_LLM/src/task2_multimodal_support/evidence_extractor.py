import re
from datetime import datetime


ERROR_KEYWORDS = re.compile(
    r"\b("
    r"error|failed|failure|declined|unable to|"
    r"not working|invalid|issue|delayed|missing|"
    r"damaged|broken|cancelled|canceled|"
    r"not received|undelivered|"
    r"has not arrived|have not arrived|"
    r"hasn't arrived|haven't arrived|"
    r"never arrived|not arrived|"
    r"has not been delivered|have not been delivered|"
    r"hasn't been delivered|haven't been delivered|"
    r"not delivered|"
    r"has not been received|have not been received|"
    r"hasn't been received|haven't been received|"
    r"has not shipped|have not shipped|"
    r"hasn't shipped|haven't shipped"
    r")\b",
    flags=re.IGNORECASE,
)


PRODUCT_PATTERNS = [
    re.compile(
        r"\bproduct\s*(?:name)?\s*[:=]?\s*"
        r"([A-Za-z][A-Za-z0-9 '\-]{0,79})",
        flags=re.IGNORECASE,
    ),
    re.compile(
        r"\bitem\s*(?:name)?\s*[:=]?\s*"
        r"([A-Za-z][A-Za-z0-9 '\-]{0,79})",
        flags=re.IGNORECASE,
    ),
    re.compile(
        r"\bpurchased\s+"
        r"([A-Za-z][A-Za-z0-9 '\-]{0,79})",
        flags=re.IGNORECASE,
    ),
    re.compile(
        r"\bfor\s+(?:a|an)\s+"
        r"([A-Za-z][A-Za-z0-9 '\-]{0,79}?)"
        r"(?=\s+\b(?:on|for|costing|priced)\b|[.,;!?]|$)",
        flags=re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:ordered|bought)\s+(?:a|an)\s+"
        r"([A-Za-z][A-Za-z0-9 '\-]{0,79}?)"
        r"(?=\s+\b(?:on|for|costing|priced)\b|[.,;!?]|$)",
        flags=re.IGNORECASE,
    ),
    # Extract product names from invoice table rows
    re.compile(
        r"(?im)^\s*\d+\s+"
        r"([A-Za-z][A-Za-z0-9 '\-]{0,79}?)"
        r"\s+\d+\s+"
        r"(?:Rs\.?|INR|USD|EUR|GBP|[$€£₹])\s*"
        r"\d[\d,]*(?:\.\d{1,2})?\s*$"
    ),
]


DATE_PATTERN = re.compile(
    r"\b\d{4}-\d{1,2}-\d{1,2}\b"
    r"|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
)


AMOUNT_PATTERN = re.compile(
    r"(?<!\w)(?:USD|EUR|GBP|INR|Rs\.?|Rupees|[$€£₹])\s*"
    r"\d[\d,]*(?:\.\d{1,2})?",
    flags=re.IGNORECASE,
)


ORDER_PATTERN = re.compile(
    r"\b(?:ORD|ORDER)[-_]?\d{4,}\b"
    r"|\border(?:\s+id)?\s*[:#=-]?\s*(\d{4,})\b"
    r"|\border\s+number\s*(?:is\s*)?(\d{4,})\b",
    flags=re.IGNORECASE,
)


def _unique(values):
    """Remove duplicates while preserving original order."""
    result = []
    seen = set()

    for value in values:
        normalized = value.casefold()

        if normalized not in seen:
            seen.add(normalized)
            result.append(value)

    return result


def _extract_dates(text):
    """Extract valid dates from supported formats."""
    valid_dates = []

    formats = (
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%d-%m-%Y",
        "%m-%d-%Y",
        "%d/%m/%y",
        "%m/%d/%y",
    )

    for value in DATE_PATTERN.findall(text):
        for date_format in formats:
            try:
                datetime.strptime(value, date_format)
                valid_dates.append(value)
                break
            except ValueError:
                continue

    return _unique(valid_dates)


def _extract_products(text):
    """Extract product names from explicitly labelled text."""
    products = []

    for pattern in PRODUCT_PATTERNS:
        for match in pattern.finditer(text):
            name = match.group(1).strip(" \t.,;:!?")

            # Stop at line breaks if the input contains multiple fields.
            name = name.splitlines()[0].strip()

            if name:
                products.append(name)

    return _unique(products)


def extract_evidence(text, source="customer_message"):
    """Extract structured evidence from customer-provided text."""

    if not isinstance(text, str):
        return {
            "success": False,
            "source": source,
            "order_ids": [],
            "dates": [],
            "amounts": [],
            "product_names": [],
            "error_messages": [],
            "missing_fields": [
                "order_ids",
                "dates",
                "amounts",
                "product_names",
                "error_messages",
            ],
            "error": "Input text must be a string.",
        }

    # Extract order IDs, including plain numeric order IDs.
    order_ids = []

    for match in ORDER_PATTERN.finditer(text):
        value = next(
            (group for group in match.groups() if group),
            match.group(0)
        )
        order_ids.append(value)

    order_ids = _unique(order_ids)

    dates = _extract_dates(text)

    amounts = _unique(AMOUNT_PATTERN.findall(text))

    product_names = _extract_products(text)

    error_messages = []

    for line in text.splitlines():
        cleaned_line = line.strip()

        if cleaned_line and ERROR_KEYWORDS.search(cleaned_line):
            error_messages.append(cleaned_line)

    error_messages = _unique(error_messages)

    extracted_fields = {
        "order_ids": order_ids,
        "dates": dates,
        "amounts": amounts,
        "product_names": product_names,
        "error_messages": error_messages,
    }

    missing_fields = [
        field
        for field, values in extracted_fields.items()
        if not values
    ]

    return {
        "success": True,
        "source": source,
        **extracted_fields,
        "missing_fields": missing_fields,
        "error": None,
    }