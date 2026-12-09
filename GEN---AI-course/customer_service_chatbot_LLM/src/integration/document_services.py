from pathlib import Path

from task2_multimodal_support.file_validator import validate_file
from task2_multimodal_support.upload_manager import save_upload
from task2_multimodal_support.image_processor import process_image
from task2_multimodal_support.pdf_processor import process_pdf
from task2_multimodal_support.evidence_extractor import extract_evidence
from task2_multimodal_support.evidence_matcher import compare_evidence


class DocumentServices:

    def process_document(self, uploaded_path, customer_message):

        path = Path(uploaded_path)

        # 1. Validate file
        validation = validate_file(path)

        if not validation["valid"]:
            return {
                "success": False,
                "message": validation["error"]
            }

        # 2. Save validated file
        upload_result = save_upload(path)

        if not upload_result["success"]:
            return {
                "success": False,
                "message": upload_result["error"]
            }

        saved_path = upload_result["saved_path"]

        # 3. Extract text
        extension = path.suffix.lower()

        if extension == ".pdf":
            processing = process_pdf(saved_path)
        else:
            processing = process_image(saved_path)

        if not processing["success"]:
            return {
                "success": False,
                "message": processing["error"]
            }

        extracted_text = processing.get("extracted_text", "")

        # 4. Extract evidence
        message_evidence = extract_evidence(
            customer_message,
            source="customer_message"
        )

        document_evidence = extract_evidence(
            extracted_text,
            source="uploaded_document"
        )

        # 5. Compare evidence
        comparison = compare_evidence(
            message_evidence,
            document_evidence
        )

        return {
            "success": True,
            "filename": upload_result["filename"],
            "saved_path": saved_path,
            "extracted_text": extracted_text,
            "message_evidence": message_evidence,
            "document_evidence": document_evidence,
            "comparison": comparison,
            "processing_warning": processing.get("error")
        }