import re


def mask_sensitive_data(text):

    text = re.sub(
        r'[\w.+-]+@[\w-]+\.[\w.-]+',
        '[EMAIL MASKED]',
        str(text)
    )

    text = re.sub(
        r'\b\d{10}\b',
        '[PHONE MASKED]',
        text
    )

    return text


def escalate_ticket(ticket, reason):

    summary = mask_sensitive_data(
        ticket.get("issue", "")
    )

    return {
        "ticket_id": ticket.get("ticket_id"),
        "escalated": True,
        "reason": reason,
        "priority": "critical",
        "status": "escalated",
        "handoff_summary": summary
    }