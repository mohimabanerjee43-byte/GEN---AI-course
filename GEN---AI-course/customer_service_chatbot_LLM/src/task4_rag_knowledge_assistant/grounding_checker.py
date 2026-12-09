import re


class GroundingChecker:

    def __init__(self, minimum_overlap=0.10):

        self.minimum_overlap = minimum_overlap

    def _extract_words(self, text):

        return set(
            re.findall(
                r'\b[a-zA-Z0-9]+\b',
                str(text).lower()
            )
        )

    def check_grounding(
        self,
        answer,
        documents
    ):

        if not documents or not answer.strip():

            return {
                "grounded": False,
                "confidence": 0.0,
                "message": "No supporting documents found"
            }

        answer_words = self._extract_words(
            answer
        )

        context_words = set()

        for document in documents:

            context_words.update(
                self._extract_words(
                    document.get("content", "")
                )
            )

        if not answer_words:

            return {
                "grounded": False,
                "confidence": 0.0,
                "message": "Answer contains no verifiable words"
            }

        overlap = (
            answer_words & context_words
        )

        confidence = (
            len(overlap) / len(answer_words)
        )

        grounded = (
            confidence >= self.minimum_overlap
        )

        return {
            "grounded": grounded,
            "confidence": round(
                confidence, 3
            ),
            "message": (
                "Answer has supporting context"
                if grounded
                else "Insufficient supporting context"
            )
        }