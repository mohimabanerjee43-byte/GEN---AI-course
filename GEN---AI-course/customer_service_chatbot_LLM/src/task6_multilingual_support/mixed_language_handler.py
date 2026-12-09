"""Detects messages containing more than one writing system/language."""
from .language_router import LanguageRouter, SCRIPT_RANGES

class MixedLanguageHandler:
    def __init__(self, router=None):
        self.router = router or LanguageRouter()

    def analyze(self, text: str) -> dict:
        if not text or not text.strip():
            return {"is_mixed": False, "languages": [], "primary_language": "unknown",
                    "needs_clarification": True}

        counts = {}
        letters = 0
        for char in text:
            if char.isalpha():
                letters += 1
                cp = ord(char)
                if cp < 128:
                    counts["en"] = counts.get("en", 0) + 1
                    continue
                for code, start, end in SCRIPT_RANGES:
                    if start <= cp <= end:
                        counts[code] = counts.get(code, 0) + 1
                        break

        detected = sorted(counts, key=counts.get, reverse=True)
        primary = detected[0] if detected else self.router.detect(text)["language"]
        is_mixed = len(detected) > 1
        return {
            "is_mixed": is_mixed,
            "languages": detected or ([primary] if primary != "unknown" else []),
            "primary_language": primary,
            "script_coverage": round(sum(counts.values()) / max(letters, 1), 2),
            "needs_clarification": not detected and self.router.detect(text)["needs_clarification"],
        }

    def detect(self, text: str) -> dict:
        return self.analyze(text)