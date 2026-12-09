import pytest
from datetime import datetime, timedelta

from src.task5_sentiment_analysis import (
    LanguageDetector,
    SentimentClassifier,
    ConfidenceScorer,
    RiskDetector,
    EscalationRules,
    AfterHoursHandler
)


# TEST 1: Language Detection
def test_language_detection():

    detector = LanguageDetector()

    assert detector.detect("Hello, how are you?")["language"] == "english"
    assert detector.detect("নমস্কার")["language"] == "bengali"
    assert detector.detect("नमस्ते")["language"] == "hindi"


# TEST 2: Sentiment Classification
def test_sentiment_classification():

    classifier = SentimentClassifier()

    result = classifier.classify("I am very happy with your service")

    assert result["sentiment"] == "positive"
    assert result["confidence"] > 0


# TEST 3: Negative Sentiment
def test_negative_sentiment():

    classifier = SentimentClassifier()

    result = classifier.classify("This is a terrible service")

    assert result["sentiment"] == "negative"


# TEST 4: Frustration Detection
def test_frustration_detection():

    classifier = SentimentClassifier()

    result = classifier.classify("I am very frustrated and angry")

    assert result["sentiment"] == "frustrated"


# TEST 5: Urgent Message Detection
def test_urgent_detection():

    classifier = SentimentClassifier()

    result = classifier.classify("This is an urgent emergency")

    assert result["sentiment"] == "urgent"


# TEST 6: Confidence Scoring
def test_confidence_scoring():

    scorer = ConfidenceScorer()

    prediction = {"confidence": 0.75}

    score = scorer.score(prediction)

    assert 0 <= score <= 1
    assert score == 0.75


# TEST 7: Risk Detection
def test_risk_detection():

    detector = RiskDetector()

    result = detector.detect(
        "My account has been hacked"
    )

    assert result["high_risk"] is True
    assert "account_compromise" in result["risk_categories"]


# TEST 8: Duplicate Payment Detection
def test_duplicate_payment():

    detector = RiskDetector()

    result = detector.detect(
        "I was charged twice for my order"
    )

    assert result["high_risk"] is True
    assert "duplicate_payment" in result["risk_categories"]


# TEST 9: Legal Threat Detection
def test_legal_threat():

    detector = RiskDetector()

    result = detector.detect(
        "I will take legal action"
    )

    assert "legal_threat" in result["risk_categories"]


# TEST 10: Escalation Rules
def test_escalation_rules():

    rules = EscalationRules()

    result = rules.evaluate(
        conversation_history=[
            "Your service is terrible",
            "I am very angry"
        ]
    )

    assert result["escalation_required"] is True
    assert len(result["reasons"]) > 0


# TEST 11: Fifteen-Minute Escalation
def test_fifteen_minute_escalation():

    rules = EscalationRules()

    now = datetime.now()

    result = rules.evaluate(
        conversation_history=[
            "I am disappointed with the service"
        ],
        created_at=now - timedelta(minutes=16),
        now=now
    )

    assert result["escalation_required"] is True


# TEST 12: Business Hours Detection
def test_business_hours():

    handler = AfterHoursHandler()

    current_time = datetime(2026, 11, 16, 11, 0)

    assert handler.is_business_hours(current_time) is True


# TEST 13: Urgent After-Hours Handling
def test_urgent_after_hours():

    handler = AfterHoursHandler()

    current_time = datetime(2026, 11, 15, 22, 0)

    result = handler.handle(
        "Urgent account issue",
        urgent=True,
        current_time=current_time
    )

    assert result["queue"] == "on_call"


# TEST 14: Normal After-Hours Handling
def test_normal_after_hours():

    handler = AfterHoursHandler()

    current_time = datetime(2026, 11, 15, 22, 0)

    result = handler.handle(
        "I need help with my order",
        urgent=False,
        current_time=current_time
    )

    assert result["queue"] == "next_working_day"


# TEST 15: Holiday Handling
def test_holiday_handling():

    handler = AfterHoursHandler(
        holidays=["2026-11-16"]
    )

    current_time = datetime(2026, 11, 16, 11, 0)

    assert handler.is_business_hours(current_time) is False


# TEST 16: Empty Message Handling
def test_empty_message():

    detector = LanguageDetector()

    result = detector.detect("")

    assert result["language"] == "unknown"
    assert result["confidence"] == 0.0


# TEST 17: Sarcasm Detection
def test_sarcasm_detection():

    classifier = SentimentClassifier()

    result = classifier.classify(
        "Wonderful service, just perfect"
    )

    assert result["sentiment"] == "sarcastic"


# TEST 18: Confidence Score Limit
def test_confidence_score_limit():

    scorer = ConfidenceScorer()

    prediction = {"confidence": 0.90}

    score = scorer.score(prediction, evidence_count=10)

    assert score <= 1.0


# TEST 19: Escalation Summary
def test_escalation_summary():

    rules = EscalationRules()

    result = rules.evaluate(
        conversation_history=[
            "My payment failed",
            "I am very angry"
        ]
    )

    assert "conversation_summary" in result
    assert "activated_conditions" in result


# TEST 20: Multiple Risk Detection
def test_multiple_risk_detection():

    detector = RiskDetector()

    result = detector.detect(
        "My account was hacked and I was charged twice"
    )

    assert result["high_risk"] is True
    assert len(result["risk_categories"]) >= 2