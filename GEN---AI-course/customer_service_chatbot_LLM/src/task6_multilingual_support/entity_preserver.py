"""Extract and protect order IDs, product codes, dates and email addresses."""
import re

PATTERNS = {
    "order_ids": re.compile(r"\b(?:order|ord|#)\s*[-:#]?\s*[A-Z0-9-]{4,}\b", re.I),
    "dates": re.compile(r"\b(?:\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}|(?:\d{1,2}\s+)?[A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4})\b"),
    "emails": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "product_codes": re.compile(r"\b(?=[A-Z0-9-]*\d)[A-Z0-9]+(?:-[A-Z0-9]+)+\b", re.I),
}

class EntityPreserver:
    def extract(self, text: str) -> dict:
        text = text or ""
        return {name: list(dict.fromkeys(pattern.findall(text)))
                for name, pattern in PATTERNS.items()}

    def protect(self, text: str):
        """Replace detected entities with stable placeholders; return text and map."""
        mapping = {}
        protected = text or ""
        index = 0
        for category, pattern in PATTERNS.items():
            def replace(match):
                nonlocal index
                token = f"__ENTITY_{index}__"
                mapping[token] = match.group(0)
                index += 1
                return token
            protected = pattern.sub(replace, protected)
        return protected, mapping

    def restore(self, text: str, mapping: dict) -> str:
        result = text or ""
        for token, value in (mapping or {}).items():
            result = result.replace(token, value)
        return result