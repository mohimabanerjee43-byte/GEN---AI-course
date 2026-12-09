import re
from datetime import datetime


def extract_ticket(conversation, evidence=None):
    text = str(conversation)

    email = re.search(
        r'[\w.+-]+@[\w-]+\.[\w.-]+',
        text
    )

    phone = re.search(
        r'(?<!\d)[6-9]\d{9}(?!\d)',
        text
    )

    order = re.search(
        r'\b(?:ORD|ORDER)[- ]?\d+\b',
        text,
        re.IGNORECASE
    )

    ticket = {
        "ticket_id": (
            "TKT-" +
            datetime.now().strftime("%Y%m%d%H%M%S%f")
        ),
        "customer": None,
        "email": email.group(0) if email else None,
        "phone": phone.group(0) if phone else None,
        "order_id": order.group(0) if order else None,
        "product": None,
        "issue": text.strip(),
        "evidence": evidence or [],
        "status": "open",
        "priority": "medium",
        "created_at": datetime.now().isoformat(),
        "assigned_agent": None
    }

    return ticket