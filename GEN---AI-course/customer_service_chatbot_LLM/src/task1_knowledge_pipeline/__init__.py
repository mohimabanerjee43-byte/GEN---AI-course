"""Knowledge base update and monitoring pipeline."""

from src.task1_knowledge_pipeline.document_scanner import (
    scan_documents,
)
from src.task1_knowledge_pipeline.document_validator import (
    validate_document,
)
from src.task1_knowledge_pipeline.duplicate_detector import (
    calculate_hash,
    find_duplicates,
)

__all__ = [
    "scan_documents",
    "validate_document",
    "calculate_hash",
    "find_duplicates",
]