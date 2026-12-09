import hashlib
import json
import shutil

from datetime import datetime, timezone
from pathlib import Path


VERSION_ROOT = Path("storage/document_versions")
MANIFEST_PATH = Path("storage/document_manifest.json")


def file_hash(file_path):
    digest = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)

    return digest.hexdigest()


def load_manifest():
    if not MANIFEST_PATH.exists():
        return {}

    try:
        return json.loads(
            MANIFEST_PATH.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError):
        return {}


def save_manifest(manifest):
    MANIFEST_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = MANIFEST_PATH.with_suffix(".tmp")

    temporary_path.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )

    temporary_path.replace(MANIFEST_PATH)


def create_version(file_path):
    """Save an immutable copy of a document version."""

    source = Path(file_path)

    if not source.is_file():
        raise FileNotFoundError(source)

    digest = file_hash(source)
    manifest = load_manifest()

    key = str(source.resolve())
    record = manifest.get(key, {})
    versions = record.get("versions", [])

    if versions and versions[-1]["sha256"] == digest:
        return versions[-1]

    version_number = len(versions) + 1

    version_directory = VERSION_ROOT / digest[:16]

    version_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination = (
        version_directory
        / f"version_{version_number}_{source.name}"
    )

    shutil.copy2(source, destination)

    version = {
        "version": version_number,
        "sha256": digest,
        "backup_path": str(destination),
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    versions.append(version)

    manifest[key] = {
        "versions": versions,
        "current_version": version_number,
    }

    save_manifest(manifest)

    return version


def rollback_version(file_path, version_number):
    """Restore a previously saved version of a document."""

    target = Path(file_path)
    manifest = load_manifest()
    key = str(target.resolve())

    record = manifest.get(key)

    if not record:
        raise ValueError("No document history exists.")

    versions = record.get("versions", [])

    selected = next(
        (
            item
            for item in versions
            if item["version"] == version_number
        ),
        None,
    )

    if selected is None:
        raise ValueError("Requested version was not found.")

    backup = Path(selected["backup_path"])

    if not backup.is_file():
        raise FileNotFoundError(backup)

    target.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = target.with_name(
        target.name + ".rollback"
    )

    shutil.copy2(backup, temporary_path)
    temporary_path.replace(target)

    record["current_version"] = version_number
    save_manifest(manifest)

    return {
        "restored": True,
        "version": version_number,
        "path": str(target),
    }