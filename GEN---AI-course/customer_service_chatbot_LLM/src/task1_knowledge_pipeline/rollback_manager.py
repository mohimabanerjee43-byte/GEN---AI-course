import time


def monitor_activation(
    health_check,
    rollback_callback,
    timeout_seconds=300,
    interval_seconds=5,
):
    """
    Monitor an activated update for up to five minutes.

    health_check must return True when the service is healthy.
    rollback_callback must restore the previous working version.
    """

    deadline = time.monotonic() + timeout_seconds

    while time.monotonic() < deadline:
        try:
            healthy = health_check()
        except Exception:
            healthy = False

        if not healthy:
            rollback_callback()

            return {
                "success": False,
                "rolled_back": True,
                "reason": "health_check_failed",
            }

        remaining = deadline - time.monotonic()

        if remaining > 0:
            time.sleep(
                min(interval_seconds, remaining)
            )

    return {
        "success": True,
        "rolled_back": False,
        "reason": None,
    }