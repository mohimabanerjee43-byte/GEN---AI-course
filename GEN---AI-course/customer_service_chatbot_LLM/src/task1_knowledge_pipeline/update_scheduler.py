from pathlib import Path

from src.task1_knowledge_pipeline.document_scanner import (
    scan_documents,
)

from src.task1_knowledge_pipeline.document_validator import (
    validate_document,
)


def prepare_update(
    knowledge_directory="storage/knowledge_base",
):
    """
    Scan the knowledge base and validate changed documents.

    This prepares candidate updates. It does not activate
    them or update the persistent manifest.
    """

    candidates = scan_documents(knowledge_directory)

    approved = []
    rejected = []

    for candidate in candidates:
        result = validate_document(candidate["path"])

        if result["valid"]:
            approved.append({
                **candidate,
                "validation": result,
            })
        else:
            rejected.append({
                **candidate,
                "validation": result,
            })

    return {
        "approved_candidates": approved,
        "rejected_candidates": rejected,
        "candidate_count": len(candidates),
    }


if __name__ == "__main__":
    result = prepare_update()

    print(
        f"Candidates: {result['candidate_count']}"
    )

    print(
        f"Valid: {len(result['approved_candidates'])}"
    )

    print(
        f"Rejected: {len(result['rejected_candidates'])}"
    )