from pathlib import Path
from io import BytesIO

from pypdf import PdfReader
from PIL import Image, UnidentifiedImageError
import pytesseract
import os

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if os.path.isfile(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


# A page with fewer characters than this may need OCR.
MIN_TEXT_CHARACTERS = 20

# Basic resource limits for PDF processing.
MAX_PDF_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_PDF_PAGES = 100
MAX_RENDER_DIMENSION = 2500


def process_pdf(pdf_path):
    """
    Extract text and metadata from a PDF.

    Uses regular text extraction first, then attempts OCR for pages
    with little or no selectable text.

    Note:
        Scanned-page OCR requires the optional PyMuPDF package.
        If it is unavailable, processing continues with selectable text
        and reports that OCR could not be performed.
    """

    path = Path(pdf_path)

    if not path.is_file():
        return _failure(path.name, f"PDF file not found: {path}")

    if path.suffix.lower() != ".pdf":
        return _failure(
            path.name,
            "Invalid file type. Please provide a PDF file.",
        )

    try:
        file_size = path.stat().st_size

        if file_size == 0:
            return _failure(path.name, "The PDF file is empty.")

        if file_size > MAX_PDF_SIZE:
            return _failure(
                path.name,
                "PDF exceeds the 10 MB size limit.",
            )

        reader = PdfReader(str(path), strict=True)

        if reader.is_encrypted:
            return _failure(
                path.name,
                "The PDF is encrypted and requires authorization.",
            )

        page_count = len(reader.pages)

        if page_count == 0:
            return _failure(
                path.name,
                "The PDF does not contain any pages.",
            )

        if page_count > MAX_PDF_PAGES:
            return _failure(
                path.name,
                "PDF exceeds the 100-page limit.",
            )

        metadata = _read_metadata(reader)
        extracted_pages = []
        warnings = []

        # Import the renderer only when OCR may be necessary.
        renderer = None

        for page_number, page in enumerate(reader.pages, start=1):
            page_text = (page.extract_text() or "").strip()
            extraction_method = "text"

            if len(page_text) < MIN_TEXT_CHARACTERS:
                if renderer is None:
                    try:
                        import pymupdf  # PyMuPDF
                        renderer = pymupdf
                    except ImportError:
                        renderer = False

                if renderer:
                    try:
                        page_text = _ocr_page(
                            renderer,
                            path,
                            page_number - 1,
                        )
                        extraction_method = (
                            "ocr" if page_text else "text"
                        )
                    except Exception as exc:
                        warnings.append(
                            f"OCR failed on page {page_number}: "
                            f"{type(exc).__name__}:{exc}"
                        )

                else:
                    warnings.append(
                        "Scanned-page OCR requires PyMuPDF; "
                        "install it with: python -m pip install pymupdf"
                    )

            extracted_pages.append(
                f"--- Page {page_number} ({extraction_method}) ---\n"
                f"{page_text}"
            )

        return {
            "success": True,
            "filename": path.name,
            "page_count": page_count,
            "metadata": metadata,
            "extracted_text": "\n\n".join(extracted_pages).strip(),
            "error": "; ".join(dict.fromkeys(warnings)) or None,
        }

    except Exception as exc:
        return _failure(
            path.name,
            f"Unable to process PDF: {type(exc).__name__}",
        )


def _read_metadata(reader):
    """Read common PDF metadata fields safely."""

    pdf_metadata = reader.metadata

    return {
        "title": pdf_metadata.title if pdf_metadata else None,
        "author": pdf_metadata.author if pdf_metadata else None,
        "subject": pdf_metadata.subject if pdf_metadata else None,
        "creator": pdf_metadata.creator if pdf_metadata else None,
    }


def _ocr_page(renderer, pdf_path, page_index):
    """Render one PDF page and run Tesseract OCR on the image."""

    with renderer.open(str(pdf_path)) as document:
        page = document.load_page(page_index)

        # Limit rendering scale to reduce memory consumption.
        width = page.rect.width
        height = page.rect.height

        if width <= 0 or height <= 0:
            return ""

        scale = min(
            2.0,
            MAX_RENDER_DIMENSION / width,
            MAX_RENDER_DIMENSION / height,
        )

        pixmap = page.get_pixmap(
            matrix=renderer.Matrix(scale, scale),
            alpha=False,
        )

        image = Image.open(BytesIO(pixmap.tobytes("png")))

        try:
            return pytesseract.image_to_string(image).strip()
        finally:
            image.close()


def _failure(filename, message):
    """Return a consistent PDF processing failure result."""

    return {
        "success": False,
        "filename": filename,
        "page_count": 0,
        "metadata": {},
        "extracted_text": "",
        "error": message,
    }