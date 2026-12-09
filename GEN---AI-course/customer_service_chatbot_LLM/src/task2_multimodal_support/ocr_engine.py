from pathlib import Path
import pytesseract
from PIL import Image

# Tesseract installation path on Windows
TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

if TESSERACT_PATH.exists():
    pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_PATH)


def extract_text_from_image(image_path: str) -> str:
    """Extract text from an image using Tesseract OCR."""
    path = Path(image_path)

    if not path.is_file():
        raise FileNotFoundError(f"Image not found: {path}")

    try:
        with Image.open(path) as image:
            return pytesseract.image_to_string(image).strip()
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError(
            "Tesseract OCR is not installed or its path is incorrect."
        ) from exc
    except Exception as exc:
        raise RuntimeError(f"OCR processing failed: {exc}") from exc