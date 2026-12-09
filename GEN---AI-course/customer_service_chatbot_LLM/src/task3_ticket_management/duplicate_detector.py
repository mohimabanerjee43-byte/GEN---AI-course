from difflib import SequenceMatcher
import re


def normalize_text(text):
    """Normalize ticket text before comparison."""
    text = str(text or "").lower().strip()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def detect_duplicate(new_ticket, existing_tickets, threshold=0.85):
    """Detect duplicate tickets using email, order ID and issue similarity."""

    if not isinstance(new_ticket, dict):
        raise TypeError("new_ticket must be a dictionary")

    if not isinstance(existing_tickets, (list, tuple)):
        existing_tickets = []

    new_email = str(new_ticket.get("email") or "").strip().lower()
    new_order = str(new_ticket.get("order_id") or "").strip().lower()
    new_issue = normalize_text(new_ticket.get("issue", ""))

    for old_ticket in existing_tickets:

        if not isinstance(old_ticket, dict):
            continue

        old_email = str(old_ticket.get("email") or "").strip().lower()
        old_order = str(old_ticket.get("order_id") or "").strip().lower()
        old_issue = normalize_text(old_ticket.get("issue", ""))

        same_email = bool(
            new_email and old_email and new_email == old_email
        )

        same_order = bool(
            new_order and old_order and new_order == old_order
        )

        similarity = 0.0

        if new_issue and old_issue:
            similarity = SequenceMatcher(
                None, new_issue, old_issue
            ).ratio()

        # Same email and order ID
        if same_email and same_order:
            return {
                "duplicate": True,
                "existing_ticket_id": old_ticket.get("ticket_id"),
                "similarity": round(similarity, 2)
            }

        # Same email and very similar issue
        if same_email and similarity >= threshold:
            return {
                "duplicate": True,
                "existing_ticket_id": old_ticket.get("ticket_id"),
                "similarity": round(similarity, 2)
            }

    return {
        "duplicate": False,
        "existing_ticket_id": None,
        "similarity": 0.0
    }


def group_related_tickets(tickets):
    """Group tickets by order ID."""

    groups = {}

    for ticket in tickets:

        if not isinstance(ticket, dict):
            continue

        order_id = str(ticket.get("order_id") or "").strip()

        if order_id:
            groups.setdefault(order_id, []).append(ticket)

    return groups