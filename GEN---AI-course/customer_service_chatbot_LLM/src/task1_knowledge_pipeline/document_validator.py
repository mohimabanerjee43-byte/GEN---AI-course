from pathlib import Path


MAX_DOCUMENT_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".txt",
    ".md",
    ".pdf",
    ".csv",
    ".json",
}


def validate_document(file_path):
    """Validate a document's basic file properties."""

    path = Path(file_path)

    if not path.exists():
        return {
            "valid": False,
            "reason": "file_not_found",
        }

    if not path.is_file():
        return {
            "valid": False,
            "reason": "not_a_file",
        }

    if path.is_symlink():
        return {
            "valid": False,
            "reason": "symbolic_links_not_allowed",
        }

    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        return {
            "valid": False,
            "reason": "unsupported_extension",
        }

    try:
        size = path.stat().st_size

        if size == 0:
            return {
                "valid": False,
                "reason": "empty_file",
            }

        if size > MAX_DOCUMENT_SIZE:
            return {
                "valid": False,
                "reason": "file_too_large",
            }

        with open(path, "rb") as file:
            header = file.read(16)

        if path.suffix.lower() == ".pdf":
            if not header.startswith(b"%PDF-"):
                return {
                    "valid": False,
                    "reason": "invalid_pdf_signature",
                }

        elif path.suffix.lower() in {
            ".txt",
            ".md",
            ".csv",
            ".json",
        }:
            path.read_text(encoding="utf-8")

    except (OSError, UnicodeDecodeError):
        return {
            "valid": False,
            "reason": "unreadable_file",
        }

    return {
        "valid": True,
        "reason": None,
        "size": size,
    }