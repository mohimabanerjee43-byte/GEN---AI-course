import hashlib
from pathlib import Path


def calculate_hash(file_path):
    """Return the SHA-256 hash of a file."""

    digest = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)

    return digest.hexdigest()


def find_duplicates(file_paths):
    """
    Group files that have identical content.

    Returns a dictionary in which each hash maps to
    the paths containing that content.
    """

    groups = {}

    for file_path in file_paths:
        path = Path(file_path)

        if not path.is_file():
            continue

        file_hash = calculate_hash(path)

        groups.setdefault(
            file_hash,
            [],
        ).append(str(path))

    return {
        file_hash: paths
        for file_hash, paths in groups.items()
        if len(paths) > 1
    }


def is_duplicate(file_path, existing_hashes):
    """Check whether a file hash already exists."""

    file_hash = calculate_hash(file_path)

    return file_hash in existing_hashes