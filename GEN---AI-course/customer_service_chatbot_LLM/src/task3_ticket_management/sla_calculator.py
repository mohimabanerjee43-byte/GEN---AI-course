from datetime import timedelta, datetime


SLA_POLICIES = {
    "critical": 60,
    "high": 240,
    "medium": 480,
    "low": 1440
}


def add_business_minutes(
    start,
    minutes,
    holidays=None
):

    holidays = set(holidays or [])

    current = start

    remaining = minutes

    while remaining > 0:

        current += timedelta(minutes=1)

        is_weekend = current.weekday() >= 5

        is_holiday = current.date().isoformat() in holidays

        if not is_weekend and not is_holiday:
            remaining -= 1

    return current


def calculate_sla(
    created_at=None,
    priority="medium",
    holidays=None
):

    if created_at is None:
        created_at = datetime.now()

    elif isinstance(created_at, str):
        created_at = datetime.fromisoformat(
            created_at
        )

    minutes = SLA_POLICIES.get(
        priority.lower(), 480
    )

    deadline = add_business_minutes(
        created_at,
        minutes,
        holidays
    )

    return {
        "created_at": created_at.isoformat(),
        "priority": priority,
        "sla_minutes": minutes,
        "deadline": deadline.isoformat()
    }