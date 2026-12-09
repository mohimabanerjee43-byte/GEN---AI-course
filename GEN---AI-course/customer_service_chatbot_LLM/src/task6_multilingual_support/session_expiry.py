"""Session lifecycle: 30-minute inactivity expiry and 24-hour restoration."""
from datetime import datetime, timedelta, timezone
from threading import RLock
from uuid import uuid4

def _utc(value=None):
    if value is None:
        return datetime.now(timezone.utc)
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)

class SessionExpiryManager:
    def __init__(self, inactivity_minutes=30, restoration_hours=24):
        if inactivity_minutes <= 0 or restoration_hours <= 0:
            raise ValueError("session durations must be positive")
        self.inactivity = timedelta(minutes=inactivity_minutes)
        self.restoration = timedelta(hours=restoration_hours)
        self._sessions = {}
        self._lock = RLock()

    def create_session(self, customer_id, now=None):
        if not customer_id:
            raise ValueError("customer_id is required")
        current = _utc(now)
        session_id = str(uuid4())
        record = {"session_id": session_id, "customer_id": str(customer_id),
                  "created_at": current, "last_activity": current,
                  "ended_at": None, "summary": ""}
        with self._lock:
            self._sessions[session_id] = record
        return self._public(record)

    def touch(self, session_id, now=None):
        current = _utc(now)
        with self._lock:
            record = self._sessions.get(session_id)
            if not record or record["ended_at"] is not None:
                return False
            if current - record["last_activity"] >= self.inactivity:
                record["ended_at"] = record["last_activity"] + self.inactivity
                return False
            record["last_activity"] = current
            return True

    def end_session(self, session_id, summary="", now=None):
        with self._lock:
            record = self._sessions.get(session_id)
            if not record:
                return False
            record["ended_at"] = _utc(now)
            record["summary"] = str(summary)
            return True

    def is_active(self, session_id, now=None):
        current = _utc(now)
        with self._lock:
            record = self._sessions.get(session_id)
            if not record or record["ended_at"] is not None:
                return False
            if current - record["last_activity"] >= self.inactivity:
                record["ended_at"] = record["last_activity"] + self.inactivity
                return False
            return True

    def restore_session(self, customer_id, now=None):
        current = _utc(now)
        with self._lock:
            candidates = [r for r in self._sessions.values()
                          if r["customer_id"] == str(customer_id)
                          and r["ended_at"] is not None
                          and current - r["ended_at"] <= self.restoration
                          and current >= r["ended_at"]]
            if not candidates:
                return None
            record = max(candidates, key=lambda r: r["ended_at"])
            record["session_id"] = str(uuid4())
            record["created_at"] = current
            record["last_activity"] = current
            record["ended_at"] = None
            self._sessions[record["session_id"]] = record.copy()
            return self._public(self._sessions[record["session_id"]])

    def get_session(self, session_id):
        with self._lock:
            record = self._sessions.get(session_id)
            return self._public(record) if record else None

    @staticmethod
    def _public(record):
        result = record.copy()
        for key in ("created_at", "last_activity", "ended_at"):
            if result[key] is not None:
                result[key] = result[key].isoformat()
        return result