class LanguageDetector:

    def detect(self, text):

        if not text or not text.strip():
            return {
                "language": "unknown",
                "confidence": 0.0
            }

        bengali = sum(
            1 for c in text
            if '\u0980' <= c <= '\u09FF'
        )

        hindi = sum(
            1 for c in text
            if '\u0900' <= c <= '\u097F'
        )

        total = sum(1 for c in text if c.isalpha())

        if total == 0:
            return {
                "language": "unknown",
                "confidence": 0.0
            }

        if bengali / total > 0.2:
            return {
                "language": "bengali",
                "confidence": 0.95
            }

        if hindi / total > 0.2:
            return {
                "language": "hindi",
                "confidence": 0.95
            }

        return {
            "language": "english",
            "confidence": 0.75
        }


def detect_language(text):
    return LanguageDetector().detect(text)