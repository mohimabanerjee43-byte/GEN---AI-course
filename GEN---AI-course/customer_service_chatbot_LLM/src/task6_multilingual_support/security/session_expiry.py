"""Security-facing wrapper for the central session lifecycle manager."""
from ..session_expiry import SessionExpiryManager

class SessionExpiryGuard:
    def __init__(self, manager=None):
        self.manager = manager or SessionExpiryManager()

    def allow_request(self, session_id, now=None):
        return self.manager.is_active(session_id, now=now)