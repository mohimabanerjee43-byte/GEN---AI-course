from pathlib import Path
from uuid import uuid4

from .file_validator import validate_file


UPLOAD_DIRECTORY = Path("storage/uploads")


def save_upload(source_path):
    """
    Validate and save a customer-support file safely.
    """

    source = Path(source_path)

    validation = validate_file(source)

    if not validation["valid"]:
        return {
            "success": False,
            "filename": source.name,
            "saved_path": None,
            "error": validation["error"],
        }

    destination = None

    try:
        UPLOAD_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True
        )

        unique_name = (
            f"{uuid4().hex}{source.suffix.lower()}"
        )

        destination = UPLOAD_DIRECTORY / unique_name

        with source.open("rb") as source_file:
            with destination.open("xb") as destination_file:

                while True:
                    chunk = source_file.read(64 * 1024)

                    if not chunk:
                        break

                    destination_file.write(chunk)

        return {
            "success": True,
            "filename": source.name,
            "saved_path": str(destination),
            "error": None,
        }

    except OSError:

        if destination is not None:
            try:
                destination.unlink(missing_ok=True)
            except OSError:
                pass

        return {
            "success": False,
            "filename": source.name,
            "saved_path": None,
            "error": "Unable to save the uploaded file.",
        }