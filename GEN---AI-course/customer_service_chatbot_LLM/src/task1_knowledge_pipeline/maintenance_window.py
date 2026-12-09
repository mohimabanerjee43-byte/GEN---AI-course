from datetime import datetime, time
from zoneinfo import ZoneInfo


def is_maintenance_window(
    start_time="02:00",
    end_time="04:00",
    timezone_name="Asia/Kolkata",
    now=None,
):
    """
    Check whether the current local time is within
    the configured maintenance window.

    Supports windows that cross midnight.
    """

    zone = ZoneInfo(timezone_name)

    if now is None:
        now = datetime.now(zone)
    elif now.tzinfo is None:
        raise ValueError(
            "now must include timezone information"
        )
    else:
        now = now.astimezone(zone)

    start = time.fromisoformat(start_time)
    end = time.fromisoformat(end_time)
    current = now.timetz().replace(tzinfo=None)

    if start == end:
        return True

    if start < end:
        return start <= current < end

    return current >= start or current < end