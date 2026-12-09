from datetime import datetime


def monitor_sla(
    created_at,
    deadline,
    now=None
):

    now = now or datetime.now()

    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(
            created_at
        )

    if isinstance(deadline, str):
        deadline = datetime.fromisoformat(
            deadline
        )

    total_seconds = (
        deadline - created_at
    ).total_seconds()

    elapsed_seconds = (
        now - created_at
    ).total_seconds()

    if total_seconds <= 0:
        return {
            "status": "invalid_sla"
        }

    percentage = (
        elapsed_seconds / total_seconds
    ) * 100

    if now >= deadline:

        status = "breached"

    elif percentage >= 75:

        status = "warning"

    else:

        status = "within_sla"

    return {
        "status": status,
        "consumed_percentage": round(
            max(0, percentage), 2
        )
    }