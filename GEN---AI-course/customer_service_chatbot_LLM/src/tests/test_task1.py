import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from src.task1_knowledge_pipeline import document_scanner
from src.task1_knowledge_pipeline import document_versioning
from src.task1_knowledge_pipeline import update_scheduler
from src.task1_knowledge_pipeline.document_validator import validate_document
from src.task1_knowledge_pipeline.duplicate_detector import (
    find_duplicates,
    is_duplicate,
)
from src.task1_knowledge_pipeline.maintenance_window import (
    is_maintenance_window,
)
from src.task1_knowledge_pipeline.quality_evaluator import (
    evaluate_quality,
)
from src.task1_knowledge_pipeline.retry_manager import (
    get_retry_time,
    retry_plan,
)
from src.task1_knowledge_pipeline.rollback_manager import (
    monitor_activation,
)


def test_document_scanner_detects_new_file(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()

    file = docs / "guide.txt"
    file.write_text("Customer support guide", encoding="utf-8")

    manifest = tmp_path / "manifest.json"

    result = document_scanner.scan_documents(
        docs, manifest
    )

    assert len(result) == 1
    assert result[0]["status"] == "new"


def test_document_scanner_detects_modified_file(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()

    file = docs / "guide.txt"
    file.write_text("Old content", encoding="utf-8")

    manifest = tmp_path / "manifest.json"

    old_hash = document_scanner.calculate_file_hash(file)
    manifest.write_text(
        json.dumps({"guide.txt": old_hash}),
        encoding="utf-8",
    )

    file.write_text("Updated content", encoding="utf-8")

    result = document_scanner.scan_documents(
        docs, manifest
    )

    assert len(result) == 1
    assert result[0]["status"] == "modified"


def test_document_validator_accepts_valid_txt(tmp_path):
    file = tmp_path / "guide.txt"
    file.write_text("Valid document", encoding="utf-8")

    result = validate_document(file)

    assert result["valid"] is True


def test_document_validator_rejects_unsupported_file(tmp_path):
    file = tmp_path / "image.exe"
    file.write_text("content")

    result = validate_document(file)

    assert result["valid"] is False
    assert result["reason"] == "unsupported_extension"


def test_document_validator_rejects_empty_file(tmp_path):
    file = tmp_path / "empty.txt"
    file.write_text("")

    result = validate_document(file)

    assert result["valid"] is False
    assert result["reason"] == "empty_file"


def test_duplicate_detector_finds_duplicates(tmp_path):
    first = tmp_path / "first.txt"
    second = tmp_path / "second.txt"

    first.write_text("same content")
    second.write_text("same content")

    duplicates = find_duplicates([first, second])

    assert len(duplicates) == 1


def test_duplicate_detector_identifies_existing_hash(tmp_path):
    file = tmp_path / "guide.txt"
    file.write_text("same content")

    from src.task1_knowledge_pipeline.duplicate_detector import calculate_hash

    existing = {calculate_hash(file)}

    assert is_duplicate(file, existing) is True


def test_quality_evaluator_approves_good_update():
    result = evaluate_quality(0.95, 0.90)

    assert result["approved"] is True


def test_quality_evaluator_rejects_low_quality():
    result = evaluate_quality(0.60, 0.90)

    assert result["approved"] is False


def test_quality_evaluator_rejects_regression():
    result = evaluate_quality(
        0.85, 0.90,
        minimum_score=0.80,
        allowed_regression=0.0,
    )

    assert result["reason"] == "quality_regression"


def test_retry_plan():
    result = retry_plan()

    assert [item["delay_minutes"] for item in result] == [
        15, 30, 60
    ]


def test_retry_time():
    now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)

    result = get_retry_time(1, now)

    assert (result - now).total_seconds() == 900


def test_invalid_retry_attempt():
    assert get_retry_time(4) is None


def test_maintenance_window_inside():
    now = datetime(
        2026, 12, 7, 9, 0,
        tzinfo=timezone.utc,
    )

    assert is_maintenance_window(
        start_time="08:00",
        end_time="10:00",
        timezone_name="UTC",
        now=now,
    ) is True


def test_maintenance_window_outside():
    now = datetime(
        2026, 12, 7, 12, 0,
        tzinfo=timezone.utc,
    )

    assert is_maintenance_window(
        start_time="08:00",
        end_time="10:00",
        timezone_name="UTC",
        now=now,
    ) is False


def test_document_versioning_and_rollback(tmp_path, monkeypatch):
    source = tmp_path / "guide.txt"
    source.write_text("Version one", encoding="utf-8")

    monkeypatch.setattr(
        document_versioning,
        "VERSION_ROOT",
        tmp_path / "versions",
    )
    monkeypatch.setattr(
        document_versioning,
        "MANIFEST_PATH",
        tmp_path / "manifest.json",
    )

    first = document_versioning.create_version(source)

    source.write_text("Version two", encoding="utf-8")

    document_versioning.create_version(source)

    result = document_versioning.rollback_version(
        source, first["version"]
    )

    assert result["restored"] is True
    assert source.read_text(encoding="utf-8") == "Version one"


def test_rollback_manager_restores_unhealthy_update():
    rollback_called = []

    result = monitor_activation(
        health_check=lambda: False,
        rollback_callback=lambda: rollback_called.append(True),
        timeout_seconds=10,
        interval_seconds=1,
    )

    assert result["rolled_back"] is True
    assert rollback_called == [True]


def test_update_scheduler_separates_valid_and_invalid(
    monkeypatch, tmp_path
):
    valid_file = tmp_path / "valid.txt"
    invalid_file = tmp_path / "invalid.txt"

    valid_file.write_text("Valid")
    invalid_file.write_text("Invalid")

    candidates = [
        {"path": str(valid_file), "status": "new"},
        {"path": str(invalid_file), "status": "new"},
    ]

    monkeypatch.setattr(
        update_scheduler,
        "scan_documents",
        lambda directory: candidates,
    )

    def fake_validate(path):
        if str(path) == str(valid_file):
            return {"valid": True, "reason": None}
        return {"valid": False, "reason": "test_invalid"}

    monkeypatch.setattr(
        update_scheduler,
        "validate_document",
        fake_validate,
    )

    result = update_scheduler.prepare_update(
        str(tmp_path)
    )

    assert result["candidate_count"] == 2
    assert len(result["approved_candidates"]) == 1
    assert len(result["rejected_candidates"]) == 1