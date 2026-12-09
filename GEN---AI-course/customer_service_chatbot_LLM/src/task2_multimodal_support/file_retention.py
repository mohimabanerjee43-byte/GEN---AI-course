from pathlib import Path
from datetime import datetime, timedelta, timezone


UPLOAD_DIRECTORY = Path("storage/uploads")


def delete_expired_files(retention_days=30, directory=None):
    """
    Delete files older than the configured retention period.

    Args:
        retention_days: Number of days files may be retained.
        directory: Optional directory override for testing.

    Returns:
        A summary of deleted and failed deletions.
    """

    if retention_days < 0:
        raise ValueError("retention_days cannot be negative.")

    target_directory = (
        Path(directory) if directory is not None else UPLOAD_DIRECTORY
    )

    if not target_directory.exists():
        return {
            "deleted": [],
            "failed": [],
            "message": "Upload directory does not exist.",
        }

    cutoff_time = datetime.now(timezone.utc) - timedelta(
        days=retention_days
    )

    deleted = []
    failed = []

    for path in target_directory.iterdir():
        if not path.is_file():
            continue

        try:
            modified_time = datetime.fromtimestamp(
                path.stat().st_mtime,
                tz=timezone.utc,
            )

            if modified_time < cutoff_time:
                path.unlink()
                deleted.append(path.name)

        except OSError:
            failed.append(path.name)

    return {
        "deleted": deleted,
        "failed": failed,
        "message": "Retention cleanup completed.",
    }