"""Lightweight language identification with optional langdetect enhancement.

Script-based detection is deterministic for common writing systems. Latin-script
language identification is intentionally marked lower-confidence unless the
optional ``langdetect`` package is installed.
"""
from __future__ import annotations

import re
from collections import Counter

LANGUAGE_NAMES = {
    "en": "English", "hi": "Hindi", "bn": "Bengali", "ta": "Tamil",
    "te": "Telugu", "ml": "Malayalam", "kn": "Kannada", "mr": "Marathi",
    "gu": "Gujarati", "pa": "Punjabi", "ur": "Urdu", "ar": "Arabic",
    "zh": "Chinese", "ja": "Japanese", "ko": "Korean", "ru": "Russian",
    "uk": "Ukrainian", "el": "Greek", "th": "Thai", "he": "Hebrew",
    "fa": "Persian", "ne": "Nepali", "si": "Sinhala", "fr": "French",
    "de": "German", "es": "Spanish", "pt": "Portuguese", "it": "Italian",
    "nl": "Dutch", "tr": "Turkish", "id": "Indonesian", "vi": "Vietnamese",
    "sw": "Swahili", "ms": "Malay", "pl": "Polish", "ro": "Romanian",
    "sv": "Swedish", "da": "Danish", "fi": "Finnish", "no": "Norwegian",
}

SCRIPT_RANGES = [
    ("ta", 0x0B80, 0x0BFF), ("te", 0x0C00, 0x0C7F),
    ("ml", 0x0D00, 0x0D7F), ("kn", 0x0C80, 0x0CFF),
    ("bn", 0x0980, 0x09FF), ("hi", 0x0900, 0x097F),
    ("gu", 0x0A80, 0x0AFF), ("pa", 0x0A00, 0x0A7F),
    ("ar", 0x0600, 0x06FF), ("ur", 0x0750, 0x077F),
    ("he", 0x0590, 0x05FF), ("th", 0x0E00, 0x0E7F),
    ("ru", 0x0400, 0x052F), ("el", 0x0370, 0x03FF),
    ("ja", 0x3040, 0x30FF), ("zh", 0x4E00, 0x9FFF),
    ("ko", 0xAC00, 0xD7AF), ("si", 0x0D80, 0x0DFF),
]

class LanguageRouter:
    def __init__(self, confidence_threshold: float = 0.60, default_language: str = "en"):
        if not 0 <= confidence_threshold <= 1:
            raise ValueError("confidence_threshold must be between 0 and 1")
        self.confidence_threshold = confidence_threshold
        self.default_language = default_language

    def detect(self, text: str) -> dict:
        if not isinstance(text, str) or not text.strip():
            return {"language": "unknown", "language_name": "Unknown",
                    "confidence": 0.0, "needs_clarification": True,
                    "method": "empty"}

        counts = Counter()
        letters = [c for c in text if c.isalpha()]
        for char in letters:
            cp = ord(char)
            for code, start, end in SCRIPT_RANGES:
                if start <= cp <= end:
                    counts[code] += 1
                    break

        if counts:
            code, count = counts.most_common(1)[0]
            ratio = count / max(len(letters), 1)
            confidence = min(0.99, 0.70 + 0.29 * ratio)
            return {"language": code, "language_name": LANGUAGE_NAMES.get(code, code),
                    "confidence": round(confidence, 2),
                    "needs_clarification": confidence < self.confidence_threshold,
                    "method": "unicode_script"}

        try:
            from langdetect import detect_langs
            guesses = detect_langs(text)
            if guesses:
                code = guesses[0].lang
                confidence = float(guesses[0].prob)
                return {"language": code, "language_name": LANGUAGE_NAMES.get(code, code),
                        "confidence": round(confidence, 2),
                        "needs_clarification": confidence < self.confidence_threshold,
                        "method": "langdetect"}
        except (ImportError, Exception):
            pass

        # A conservative English fallback; short/transliterated text is ambiguous.
        words = set(re.findall(r"[a-zA-Z]+", text.lower()))
        english_markers = {"the", "is", "are", "please", "help", "order", "my", "and", "you"}
        confidence = 0.72 if words & english_markers else 0.40
        code = "en" if confidence >= self.confidence_threshold else "unknown"
        return {"language": code, "language_name": LANGUAGE_NAMES.get(code, "Unknown"),
                "confidence": confidence,
                "needs_clarification": code == "unknown",
                "method": "latin_heuristic"}

    def route(self, text: str, supported_languages=None) -> dict:
        result = self.detect(text)
        supported = set(supported_languages or LANGUAGE_NAMES.keys())
        result["supported"] = result["language"] in supported
        result["route"] = result["language"] if result["supported"] else "clarification"
        if not result["supported"]:
            result["needs_clarification"] = True
        return result

def detect_language(text: str) -> dict:
    return LanguageRouter().detect(text)