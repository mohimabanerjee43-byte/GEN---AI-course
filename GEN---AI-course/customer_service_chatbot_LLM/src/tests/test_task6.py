from datetime import datetime, timedelta, timezone
import pytest

from src.task6_multilingual_support import (
    LanguageRouter, MixedLanguageHandler, ContextManager, EntityPreserver,
    SessionExpiryManager, SpellingCorrector, TranslationService,
)
from src.task6_multilingual_support.database import DatabaseManager
from src.task6_multilingual_support.monitoring import FailureMonitor, LatencyMonitor, MetricsCollector
from src.task6_multilingual_support.security import Authentication, Authorization, DataMasker

def test_tamil_detection():
    result = LanguageRouter().detect("வணக்கம்")
    assert result["language"] == "ta"
    assert result["confidence"] >= 0.6

def test_hindi_detection():
    assert LanguageRouter().detect("नमस्ते")["language"] == "hi"

def test_bengali_detection():
    assert LanguageRouter().detect("নমস্কার")["language"] == "bn"

def test_telugu_detection():
    assert LanguageRouter().detect("నమస్కారం")["language"] == "te"

def test_empty_language_clarification():
    result = LanguageRouter().detect("")
    assert result["needs_clarification"] is True

def test_unsupported_language_routes_to_clarification():
    result = LanguageRouter().route("வணக்கம்", supported_languages={"en"})
    assert result["route"] == "clarification"

def test_mixed_script_detection():
    result = MixedLanguageHandler().analyze("Hello வணக்கம்")
    assert result["is_mixed"] is True
    assert "ta" in result["languages"]

def test_context_retains_at_least_ten_messages():
    manager = ContextManager()
    for i in range(12):
        manager.add_message("s1", "user", f"message {i}")
    messages = manager.get_context("s1")
    assert len(messages) == 10
    assert messages[0]["content"] == "message 2"

def test_context_isolates_sessions():
    manager = ContextManager()
    manager.add_message("one", "user", "first")
    manager.add_message("two", "user", "second")
    assert manager.get_context("one")[0]["content"] == "first"
    assert manager.get_context("two")[0]["content"] == "second"

def test_entity_preservation_round_trip():
    helper = EntityPreserver()
    original = "Order ORD-12345 product SKU-AB12 date 2026-11-15"
    protected, mapping = helper.protect(original)
    assert "ORD-12345" not in protected
    assert helper.restore(protected, mapping) == original

def test_entity_extraction():
    result = EntityPreserver().extract("Order ORD-12345 contact a@b.com")
    assert result["order_ids"]
    assert result["emails"] == ["a@b.com"]

def test_session_expires_after_thirty_minutes():
    manager = SessionExpiryManager()
    start = datetime(2026, 11, 15, 10, 0, tzinfo=timezone.utc)
    session = manager.create_session("customer-1", now=start)
    assert manager.is_active(session["session_id"], now=start + timedelta(minutes=29))
    assert not manager.is_active(session["session_id"], now=start + timedelta(minutes=30))

def test_session_can_be_restored_within_twenty_four_hours():
    manager = SessionExpiryManager()
    start = datetime(2026, 11, 15, 10, 0, tzinfo=timezone.utc)
    session = manager.create_session("customer-1", now=start)
    manager.end_session(session["session_id"], summary="Order support", now=start + timedelta(minutes=30))
    restored = manager.restore_session("customer-1", now=start + timedelta(hours=2))
    assert restored is not None
    assert restored["customer_id"] == "customer-1"

def test_session_not_restored_after_twenty_four_hours():
    manager = SessionExpiryManager()
    start = datetime(2026, 11, 15, 10, 0, tzinfo=timezone.utc)
    session = manager.create_session("customer-1", now=start)
    manager.end_session(session["session_id"], now=start + timedelta(minutes=30))
    assert manager.restore_session("customer-1", now=start + timedelta(hours=25)) is None

def test_spelling_correction_is_configurable():
    corrector = SpellingCorrector({"helo": "hello"})
    assert corrector.correct_text("helo") == "hello"

def test_translation_requires_provider():
    result = TranslationService().translate("hello", "en", "ta")
    assert result["translated"] is False
    assert result["translated_text"] is None

def test_translation_provider():
    service = TranslationService(provider=lambda text, src, dst: "வணக்கம்")
    result = service.translate("hello", "en", "ta")
    assert result["translated_text"] == "வணக்கம்"

def test_database_persists_session_and_messages(tmp_path):
    db = DatabaseManager(tmp_path / "sessions.db")
    now = datetime.now(timezone.utc).isoformat()
    session = {"session_id": "s1", "customer_id": "c1", "created_at": now,
               "last_activity": now, "ended_at": None, "summary": ""}
    db.save_session(session)
    db.add_message("s1", "user", "வணக்கம்", "ta")
    assert db.get_session("s1")["customer_id"] == "c1"
    assert db.get_messages("s1")[0]["language"] == "ta"

def test_authentication():
    auth = Authentication({"secret-token": "customer-1"})
    assert auth.authenticate("secret-token")["user_id"] == "customer-1"
    assert auth.authenticate("wrong") is None

def test_authorization():
    authz = Authorization()
    assert authz.is_allowed("customer", "own_session:read")
    assert not authz.is_allowed("customer", "sessions:read")

def test_data_masking():
    masked = DataMasker().mask("Email a@b.com phone +1 202 555 0198")
    assert "[EMAIL]" in masked
    assert "[PHONE]" in masked

def test_failure_monitor():
    monitor = FailureMonitor()
    monitor.record("translation", "provider unavailable")
    assert monitor.count() == 1

def test_latency_monitor():
    monitor = LatencyMonitor()
    assert monitor.measure(lambda: 42) == 42
    assert monitor.last_seconds >= 0

def test_metrics_collector():
    metrics = MetricsCollector()
    metrics.increment("messages")
    metrics.observe("confidence", 0.9)
    assert metrics.snapshot()["counters"]["messages"] == 1