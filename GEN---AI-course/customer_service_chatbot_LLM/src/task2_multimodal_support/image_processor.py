from pathlib import Path

from .ocr_engine import extract_text_from_image


def process_image(image_path):
    """
    Process a customer screenshot or product image.

    Returns OCR text and basic image metadata.
    """
    path = Path(image_path)

    try:
        from PIL import Image

        if not path.is_file():
            return {
                "success": False,
                "error": f"Image file not found: {path}",
            }

        # Verify that the image is valid.
        with Image.open(path) as image:
            image.verify()

        # Read image metadata.
        with Image.open(path) as image:
            width, height = image.size
            image_format = image.format

        # Your OCR engine returns a string, not a dictionary.
        extracted_text = extract_text_from_image(str(path))

        return {
            "success": True,
            "filename": path.name,
            "width": width,
            "height": height,
            "format": image_format,
            "extracted_text": extracted_text,
            "error": None,
        }

    except ImportError:
        return {
            "success": False,
            "error": "Pillow is not installed. Run pip install Pillow.",
        }

    except Exception as exc:
        return {
            "success": False,
            "error": f"Unable to process the image: {exc}",
        }