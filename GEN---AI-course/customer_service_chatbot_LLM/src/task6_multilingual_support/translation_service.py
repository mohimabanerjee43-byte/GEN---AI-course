"""Translation adapter.

A real translation provider must be injected. This module deliberately does not
pretend that copying text is translation or send customer data to an unknown API.
"""
class TranslationService:
    def __init__(self, provider=None, supported_languages=None):
        self.provider = provider
        self.supported_languages = set(supported_languages or [])

    def translate(self, text: str, source_language: str, target_language: str) -> dict:
        if not isinstance(text, str):
            raise TypeError("text must be a string")
        if source_language == target_language:
            return {"translated_text": text, "source_language": source_language,
                    "target_language": target_language, "translated": False}
        if self.provider is None:
            return {"translated_text": None, "source_language": source_language,
                    "target_language": target_language, "translated": False,
                    "error": "No translation provider configured"}
        result = self.provider(text, source_language, target_language)
        if not isinstance(result, str):
            raise ValueError("translation provider must return a string")
        return {"translated_text": result, "source_language": source_language,
                "target_language": target_language, "translated": True}

    def is_supported(self, language_code: str) -> bool:
        return not self.supported_languages or language_code in self.supported_languages