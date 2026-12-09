"""Mask common personal and payment data before logging or display."""
import re

class DataMasker:
    PATTERNS = [
        (re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), "[EMAIL]"),
        (re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)"), "[PHONE]"),
        (re.compile(r"\b(?:\d[ -]*?){13,19}\b"), "[PAYMENT_CARD]"),
    ]

    def mask(self, text):
        result = str(text)
        for pattern, replacement in self.PATTERNS:
            result = pattern.sub(replacement, result)
        return result

    def mask_dict(self, data):
        if isinstance(data, dict):
            return {k: self.mask(v) if isinstance(v, str) else self.mask_dict(v)
                    if isinstance(v, (dict, list)) else v for k, v in data.items()}
        if isinstance(data, list):
            return [self.mask_dict(item) if isinstance(item, (dict, list))
                    else self.mask(item) if isinstance(item, str) else item for item in data]
        return self.mask(data)