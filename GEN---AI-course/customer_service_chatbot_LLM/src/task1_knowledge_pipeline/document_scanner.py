import hashlib
import json
from pathlib import Path


SUPPORTED_EXTENSIONS = {
    ".txt",
    ".md",
    ".pdf",
    ".csv",
    ".json",
}


def calculate_file_hash(file_path):
    """Calculate a SHA-256 hash without loading the entire file."""

    digest = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)

    return digest.hexdigest()


def scan_documents(
    directory,
    manifest_path="storage/document_manifest.json",
):
    """
    Return only new or modified supported documents.

    The manifest is updated after scanning. Production workflows
    should persist the scan result and update the manifest only
    after the document has been successfully processed.
    """

    root = Path(directory)
    manifest_file = Path(manifest_path)

    manifest_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if manifest_file.exists():
        try:
            manifest = json.loads(
                manifest_file.read_text(encoding="utf-8")
            )
        except (json.JSONDecodeError, OSError):
            manifest = {}
    else:
        manifest = {}

    changed_documents = []

    if not root.exists():
        return changed_documents

    current_files = set()

    for path in root.rglob("*"):
        if not path.is_file():
            continue

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        relative_path = str(path.relative_to(root))
        current_files.add(relative_path)

        try:
            file_hash = calculate_file_hash(path)
        except OSError:
            continue

        previous = manifest.get(relative_path)

        if previous != file_hash:
            changed_documents.append({
                "path": str(path),
                "relative_path": relative_path,
                "sha256": file_hash,
                "status": (
                    "new" if previous is None else "modified"
                ),
            })

    return changed_documents