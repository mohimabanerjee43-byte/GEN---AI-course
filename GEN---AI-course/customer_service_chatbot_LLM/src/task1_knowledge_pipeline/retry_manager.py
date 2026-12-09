from datetime import datetime, timedelta, timezone


RETRY_DELAYS_MINUTES = [15, 30, 60]


def get_retry_time(attempt_number, now=None):
    """
    Return the next retry timestamp.

    attempt_number starts at 1.
    """

    if not 1 <= attempt_number <= len(
        RETRY_DELAYS_MINUTES
    ):
        return None

    if now is None:
        now = datetime.now(timezone.utc)

    delay = RETRY_DELAYS_MINUTES[
        attempt_number - 1
    ]

    return now + timedelta(minutes=delay)


def retry_plan():
    """Return all configured retry delays."""

    return [
        {
            "attempt": index + 1,
            "delay_minutes": delay,
        }
        for index, delay in enumerate(
            RETRY_DELAYS_MINUTES
        )
    ]