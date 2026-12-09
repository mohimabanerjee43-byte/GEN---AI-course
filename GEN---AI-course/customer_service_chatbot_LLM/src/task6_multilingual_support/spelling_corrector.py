"""Conservative configurable spelling correction.

No automatic rewrite is performed unless a caller supplies a reviewed dictionary;
this avoids changing order IDs, names, dates, or product codes.
"""
class SpellingCorrector:
    def __init__(self, corrections=None):
        self.corrections = {str(k).casefold(): str(v)
                            for k, v in (corrections or {}).items()}

    def correct(self, text: str) -> dict:
        if not isinstance(text, str):
            raise TypeError("text must be a string")
        words = text.split()
        corrected = [self.corrections.get(word.casefold(), word) for word in words]
        output = " ".join(corrected)
        return {"text": output, "changed": output != text,
                "corrections": len([1 for a, b in zip(words, corrected) if a != b])}

    def correct_text(self, text: str) -> str:
        return self.correct(text)["text"]