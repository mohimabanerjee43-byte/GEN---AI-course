from pathlib import Path
from datetime import datetime, timedelta, timezone
import os
import time

import pytest
from PIL import Image
from pypdf import PdfWriter

from src.task2_multimodal_support.file_validator import validate_file
from src.task2_multimodal_support import upload_manager
from src.task2_multimodal_support.file_retention import delete_expired_files


def create_image(path, image_format="PNG"):
    image = Image.new("RGB", (100, 100), "white")
    image.save(path, format=image_format)
    return path


def create_pdf(path):
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)

    with open(path, "wb") as file:
        writer.write(file)

    return path


# ---------------- FILE VALIDATION TESTS ----------------

def test_valid_png_file(tmp_path):
    file_path = create_image(tmp_path / "sample.png")

    result = validate_file(file_path)

    assert result["valid"] is True
    assert result["filename"] == "sample.png"
    assert result["error"] is None


def test_valid_pdf_file(tmp_path):
    file_path = create_pdf(tmp_path / "sample.pdf")

    result = validate_file(file_path)

    assert result["valid"] is True
    assert result["filename"] == "sample.pdf"


def test_missing_file_is_rejected(tmp_path):
    result = validate_file(tmp_path / "missing.png")

    assert result["valid"] is False
    assert result["error"] == "File does not exist."


def test_unsupported_extension_is_rejected(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Sample text")

    result = validate_file(file_path)

    assert result["valid"] is False
    assert result["error"] == "Unsupported file extension."


def test_empty_file_is_rejected(tmp_path):
    file_path = tmp_path / "empty.png"
    file_path.write_bytes(b"")

    result = validate_file(file_path)

    assert result["valid"] is False
    assert result["error"] == "File is empty."


def test_corrupted_image_is_rejected(tmp_path):
    file_path = tmp_path / "corrupted.png"
    file_path.write_bytes(b"not a real image")

    result = validate_file(file_path)

    assert result["valid"] is False


def test_extension_and_image_format_mismatch(tmp_path):
    file_path = tmp_path / "wrong.jpg"
    create_image(file_path, "PNG")

    result = validate_file(file_path)

    assert result["valid"] is False
    assert "does not match" in result["error"]


def test_file_over_10mb_is_rejected(tmp_path):
    file_path = tmp_path / "large.png"

    with open(file_path, "wb") as file:
        file.truncate(10 * 1024 * 1024 + 1)

    result = validate_file(file_path)

    assert result["valid"] is False
    assert "10 MB" in result["error"]


def test_invalid_pdf_is_rejected(tmp_path):
    file_path = tmp_path / "invalid.pdf"
    file_path.write_bytes(b"This is not a PDF")

    result = validate_file(file_path)

    assert result["valid"] is False


# ---------------- UPLOAD MANAGER TESTS ----------------

def test_upload_manager_saves_valid_file(tmp_path, monkeypatch):
    source = create_image(tmp_path / "upload.png")
    upload_directory = tmp_path / "uploads"

    monkeypatch.setattr(
        upload_manager,
        "UPLOAD_DIRECTORY",
        upload_directory
    )

    result = upload_manager.save_upload(source)

    assert result["success"] is True
    assert result["saved_path"] is not None

    saved_file = Path(result["saved_path"])

    assert saved_file.exists()
    assert saved_file.read_bytes() == source.read_bytes()


def test_upload_manager_rejects_invalid_file(tmp_path, monkeypatch):
    source = tmp_path / "invalid.txt"
    source.write_text("Invalid upload")

    monkeypatch.setattr(
        upload_manager,
        "UPLOAD_DIRECTORY",
        tmp_path / "uploads"
    )

    result = upload_manager.save_upload(source)

    assert result["success"] is False
    assert result["saved_path"] is None


# ---------------- FILE RETENTION TESTS ----------------

def test_retention_deletes_expired_file(tmp_path):
    old_file = tmp_path / "old_upload.txt"
    old_file.write_text("Old file")

    old_timestamp = time.time() - (40 * 24 * 60 * 60)
    os.utime(old_file, (old_timestamp, old_timestamp))

    result = delete_expired_files(
        retention_days=30,
        directory=tmp_path
    )

    assert "old_upload.txt" in result["deleted"]
    assert not old_file.exists()


def test_retention_keeps_recent_file(tmp_path):
    recent_file = tmp_path / "recent_upload.txt"
    recent_file.write_text("Recent file")

    result = delete_expired_files(
        retention_days=30,
        directory=tmp_path
    )

    assert recent_file.exists()
    assert "recent_upload.txt" not in result["deleted"]


def test_retention_rejects_negative_days(tmp_path):
    with pytest.raises(ValueError):
        delete_expired_files(
            retention_days=-1,
            directory=tmp_path
        )


def test_retention_handles_missing_directory(tmp_path):
    missing_directory = tmp_path / "missing"

    result = delete_expired_files(
        directory=missing_directory
    )

    assert result["deleted"] == []
    assert result["failed"] == []
# ---------------- OCR ENGINE TESTS ----------------

def test_ocr_engine_extracts_text(tmp_path, monkeypatch):
    from src.task2_multimodal_support import ocr_engine

    image_path = create_image(tmp_path / "ocr.png")

    monkeypatch.setattr(
        ocr_engine.pytesseract,
        "image_to_string",
        lambda image: "Order ID: 123456"
    )

    result = ocr_engine.extract_text_from_image(str(image_path))

    assert result == "Order ID: 123456"


def test_ocr_engine_missing_image_raises_error(tmp_path):
    from src.task2_multimodal_support.ocr_engine import (
        extract_text_from_image
    )

    with pytest.raises(FileNotFoundError):
        extract_text_from_image(str(tmp_path / "missing.png"))


# ---------------- IMAGE PROCESSOR TESTS ----------------

def test_image_processor_success(tmp_path, monkeypatch):
    from src.task2_multimodal_support import image_processor

    image_path = create_image(tmp_path / "invoice.png")

    monkeypatch.setattr(
        image_processor,
        "extract_text_from_image",
        lambda path: "Order ID: 123456"
    )

    result = image_processor.process_image(image_path)

    assert result["success"] is True
    assert result["filename"] == "invoice.png"
    assert result["width"] == 100
    assert result["height"] == 100
    assert result["extracted_text"] == "Order ID: 123456"


def test_image_processor_missing_file(tmp_path):
    from src.task2_multimodal_support.image_processor import process_image

    result = process_image(tmp_path / "missing.png")

    assert result["success"] is False


# ---------------- EVIDENCE EXTRACTION TESTS ----------------

def test_extract_order_id():
    from src.task2_multimodal_support.evidence_extractor import extract_evidence

    result = extract_evidence("Order ID: 123456")

    assert result["success"] is True
    assert "123456" in result["order_ids"]


def test_extract_date():
    from src.task2_multimodal_support.evidence_extractor import extract_evidence

    result = extract_evidence("Order date: 06/12/2026")

    assert "06/12/2026" in result["dates"]


def test_extract_amount():
    from src.task2_multimodal_support.evidence_extractor import extract_evidence

    result = extract_evidence("The total amount is INR 500")

    assert "INR 500" in result["amounts"]


def test_extract_product_name():
    from src.task2_multimodal_support.evidence_extractor import extract_evidence

    result = extract_evidence("Product: Notebook")

    assert "Notebook" in result["product_names"]


def test_extract_error_message():
    from src.task2_multimodal_support.evidence_extractor import extract_evidence

    result = extract_evidence("Payment failed due to an error.")

    assert len(result["error_messages"]) > 0


def test_extract_evidence_missing_fields():
    from src.task2_multimodal_support.evidence_extractor import extract_evidence

    result = extract_evidence("Hello, I need help.")

    assert result["success"] is True
    assert "order_ids" in result["missing_fields"]
    assert "amounts" in result["missing_fields"]


def test_extract_evidence_rejects_non_string():
    from src.task2_multimodal_support.evidence_extractor import extract_evidence

    result = extract_evidence(None)

    assert result["success"] is False
    assert result["error"] == "Input text must be a string."


# ---------------- EVIDENCE MATCHING TESTS ----------------

def test_evidence_full_match():
    from src.task2_multimodal_support.evidence_matcher import compare_evidence

    message = {
        "order_ids": ["123456"],
        "dates": ["06/12/2026"],
        "amounts": ["INR 500"],
        "product_names": ["Notebook"]
    }

    document = {
        "order_ids": ["123456"],
        "dates": ["06/12/2026"],
        "amounts": ["Rs 500"],
        "product_names": ["Notebook"]
    }

    result = compare_evidence(message, document)

    assert result["status"] == "full_match"
    assert result["requires_clarification"] is False


def test_evidence_detects_conflicting_amounts():
    from src.task2_multimodal_support.evidence_matcher import compare_evidence

    message = {
        "order_ids": ["123456"],
        "dates": ["06/12/2026"],
        "amounts": ["INR 500"],
        "product_names": ["Notebook"]
    }

    document = {
        "order_ids": ["123456"],
        "dates": ["06/12/2026"],
        "amounts": ["INR 700"],
        "product_names": ["Notebook"]
    }

    result = compare_evidence(message, document)

    assert result["status"] == "conflict"
    assert "amounts" in result["conflicts"]
    assert result["requires_clarification"] is True


def test_evidence_detects_missing_information():
    from src.task2_multimodal_support.evidence_matcher import compare_evidence

    message = {
        "order_ids": ["123456"],
        "amounts": ["INR 500"],
        "product_names": ["Notebook"]
    }

    document = {
        "order_ids": ["123456"],
        "dates": ["06/12/2026"],
        "amounts": ["INR 500"],
        "product_names": ["Notebook"]
    }

    result = compare_evidence(message, document)

    assert result["status"] == "partial_match"
    assert "dates" in result["missing"]
    assert result["requires_clarification"] is True


def test_evidence_rejects_invalid_input():
    from src.task2_multimodal_support.evidence_matcher import compare_evidence

    with pytest.raises(TypeError):
        compare_evidence("invalid", {})
# ---------------- PDF PROCESSOR TESTS ----------------

def test_pdf_processor_extracts_text(tmp_path):
    from src.task2_multimodal_support.pdf_processor import process_pdf
    from pypdf import PdfWriter
    from reportlab.pdfgen import canvas

    pdf_path = tmp_path / "text_document.pdf"

    # Create a PDF with selectable text.
    c = canvas.Canvas(str(pdf_path))
    c.drawString(100, 700, "Customer order number is 123456.")
    c.save()

    result = process_pdf(pdf_path)

    assert result["success"] is True
    assert result["page_count"] == 1
    assert "123456" in result["extracted_text"]


def test_pdf_processor_missing_file(tmp_path):
    from src.task2_multimodal_support.pdf_processor import process_pdf

    result = process_pdf(tmp_path / "missing.pdf")

    assert result["success"] is False
    assert result["page_count"] == 0


def test_pdf_processor_rejects_wrong_extension(tmp_path):
    from src.task2_multimodal_support.pdf_processor import process_pdf

    file_path = tmp_path / "document.txt"
    file_path.write_text("Not a PDF")

    result = process_pdf(file_path)

    assert result["success"] is False
    assert "Invalid file type" in result["error"]


def test_pdf_processor_rejects_empty_pdf(tmp_path):
    from src.task2_multimodal_support.pdf_processor import process_pdf

    file_path = tmp_path / "empty.pdf"
    file_path.write_bytes(b"")

    result = process_pdf(file_path)

    assert result["success"] is False
    assert "empty" in result["error"].lower()


def test_pdf_processor_rejects_corrupted_pdf(tmp_path):
    from src.task2_multimodal_support.pdf_processor import process_pdf

    file_path = tmp_path / "corrupted.pdf"
    file_path.write_bytes(b"%PDF-invalid-content")

    result = process_pdf(file_path)

    assert result["success"] is False


# ---------------- BACKGROUND QUEUE TESTS ----------------

def test_background_queue_completes_job():
    from src.task2_multimodal_support.background_queue import BackgroundQueue

    queue = BackgroundQueue(max_workers=1)

    try:
        job_id = queue.submit(lambda x: x + 10, 5)
        status = queue.get_status(job_id)

        assert status["status"] == "completed"
        assert status["result"] == 15
        assert status["notification"] == "Processing completed."

    finally:
        queue.shutdown()


def test_background_queue_handles_failed_job():
    from src.task2_multimodal_support.background_queue import BackgroundQueue

    def failing_function():
        raise ValueError("Test failure")

    queue = BackgroundQueue(max_workers=1)

    try:
        job_id = queue.submit(failing_function)
        status = queue.get_status(job_id)

        assert status["status"] == "failed"
        assert status["error"] == "ValueError"
        assert status["notification"] == (
            "Processing failed. Please try again."
        )

    finally:
        queue.shutdown()


def test_background_queue_unknown_job():
    from src.task2_multimodal_support.background_queue import BackgroundQueue

    queue = BackgroundQueue(max_workers=1)

    try:
        status = queue.get_status("unknown-job-id")

        assert status["status"] == "not_found"

    finally:
        queue.shutdown()