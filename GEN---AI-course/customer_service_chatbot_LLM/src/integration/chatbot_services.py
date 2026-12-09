from src.task5_sentiment_analysis.sentiment_classifier import (
    SentimentClassifier
)
from src.task5_sentiment_analysis.risk_detector import RiskDetector
from src.task5_sentiment_analysis.confidence_scorer import (
    ConfidenceScorer
)

from src.task6_multilingual_support.language_router import LanguageRouter
from src.task6_multilingual_support.mixed_language_handler import (
    MixedLanguageHandler
)
from src.task6_multilingual_support.security.data_masking import DataMasker
from src.task6_multilingual_support.translation_service import TranslationService
from src.task6_multilingual_support.local_translation_provider import (
    LocalMarianTranslationProvider
)


class ChatbotServices:

    def __init__(self):
        self.sentiment = SentimentClassifier()
        self.risk = RiskDetector()
        self.confidence = ConfidenceScorer()
        self.language = LanguageRouter()
        self.mixed_language = MixedLanguageHandler()
        self.data_masker = DataMasker()

        # Local Bengali-English translation provider
        self.translation_provider = LocalMarianTranslationProvider()

        self.translation = TranslationService(
          provider=self.translation_provider,
          supported_languages={
             "en", "hi", "ta", "bn", "te",
             "ml", "gu", "pa", "kn", "mr", "as", "or"
       }
    )

    def analyze_message(self, message):

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty.")

        sentiment_result = self.sentiment.classify(message)
        risk_result = self.risk.detect(message)
        language_result = self.language.route(message)
        mixed_result = self.mixed_language.analyze(message)

        return {
            "sentiment": sentiment_result,
            "risk": risk_result,
            "language": language_result,
            "mixed_language": mixed_result,
            "masked_message": self.data_masker.mask(message)
        }

    def translate_for_faq(self, message, language_code):

        if language_code == "en":
            return message

        if not self.translation.is_supported(language_code):
            raise ValueError(
                f"FAQ translation is not yet configured for: {language_code}"
            )

        result = self.translation.translate(
            message,
            language_code,
            "en"
        )

        if not result["translated"]:
            raise RuntimeError("Could not translate the customer message.")

        return result["translated_text"]

    def translate_faq_answer(self, answer, language_code):

        if language_code == "en":
            return answer

        if not self.translation.is_supported(language_code):
            raise ValueError(
                f"FAQ response translation is not yet configured for: {language_code}"
            )

        result = self.translation.translate(
            answer,
            "en",
            language_code
        )

        if not result["translated"]:
            raise RuntimeError("Could not translate the FAQ answer.")

        return result["translated_text"]

    def get_safe_message(self, message):
        return self.data_masker.mask(message)