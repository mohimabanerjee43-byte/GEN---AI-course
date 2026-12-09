from pathlib import Path

from PIL import Image, UnidentifiedImageError
from pypdf import PdfReader


ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".pdf"}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_IMAGE_DIMENSION = 8000
MAX_IMAGE_PIXELS = 25_000_000
MAX_PDF_PAGES = 100

ALLOWED_IMAGE_FORMATS = {
    ".png": {"PNG"},
    ".jpg": {"JPEG"},
    ".jpeg": {"JPEG"},
    ".webp": {"WEBP"},
}


def _invalid(filename, error):
    """Return a consistent validation failure result."""
    return {
        "valid": False,
        "filename": filename,
        "error": error,
    }


def validate_file(file_path):
    """
    Validate a customer-support image or PDF before processing.

    This is a basic validation layer, not a malware scanner.
    """

    try:
        path = Path(file_path)

        if not path.is_file():
            return _invalid(path.name, "File does not exist.")

        extension = path.suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            return _invalid(
                path.name,
                "Unsupported file extension.",
            )

        file_size = path.stat().st_size

        if file_size == 0:
            return _invalid(path.name, "File is empty.")

        if file_size > MAX_FILE_SIZE:
            return _invalid(
                path.name,
                "File exceeds the 10 MB size limit.",
            )

        if extension == ".pdf":
            return _validate_pdf(path, file_size)

        return _validate_image(path, file_size, extension)

    except (OSError, ValueError):
        return _invalid(
            Path(file_path).name,
            "File could not be accessed or validated.",
        )


def _validate_image(path, file_size, extension):
    """Validate image format, integrity, and dimensions."""

    try:
        with Image.open(path) as image:
            image_format = image.format
            width, height = image.size

            if image_format not in ALLOWED_IMAGE_FORMATS[extension]:
                return _invalid(
                    path.name,
                    "File extension does not match its image format.",
                )

            if width <= 0 or height <= 0:
                return _invalid(
                    path.name,
                    "Image dimensions are invalid.",
                )

            if (
                width > MAX_IMAGE_DIMENSION
                or height > MAX_IMAGE_DIMENSION
            ):
                return _invalid(
                    path.name,
                    "Image dimensions exceed the allowed limit.",
                )

            if width * height > MAX_IMAGE_PIXELS:
                return _invalid(
                    path.name,
                    "Image contains too many pixels.",
                )

            image.verify()

        return {
            "valid": True,
            "filename": path.name,
            "size_bytes": file_size,
            "error": None,
        }

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ):
        return _invalid(
            path.name,
            "Image is invalid, corrupted, or unsafe to process.",
        )


def _validate_pdf(path, file_size):
    """Validate PDF signature, readability, and page count."""

    try:
        with path.open("rb") as file:
            if file.read(5) != b"%PDF-":
                return _invalid(
                    path.name,
                    "File does not have a valid PDF header.",
                )

        reader = PdfReader(str(path), strict=True)

        if reader.is_encrypted:
            return _invalid(
                path.name,
                "Encrypted PDFs are not supported.",
            )

        page_count = len(reader.pages)

        if page_count == 0:
            return _invalid(
                path.name,
                "PDF does not contain any pages.",
            )

        if page_count > MAX_PDF_PAGES:
            return _invalid(
                path.name,
                "PDF exceeds the 100-page limit.",
            )

        return {
            "valid": True,
            "filename": path.name,
            "size_bytes": file_size,
            "error": None,
        }

    except Exception:
        return _invalid(
            path.name,
            "PDF is invalid, corrupted, or unreadable.",
        )