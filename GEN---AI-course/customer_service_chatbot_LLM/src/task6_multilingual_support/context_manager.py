"""Thread-safe per-conversation context with a configurable message window."""
from collections import defaultdict, deque
from datetime import datetime, timezone
from threading import RLock

class ContextManager:
    def __init__(self, max_messages: int = 10):
        if max_messages < 10:
            raise ValueError("max_messages must be at least 10 for Task 6")
        self.max_messages = max_messages
        self._contexts = defaultdict(lambda: deque(maxlen=self.max_messages))
        self._lock = RLock()

    def add_message(self, session_id: str, role: str, content: str, language=None):
        if not session_id:
            raise ValueError("session_id is required")
        if role not in {"user", "assistant", "system"}:
            raise ValueError("role must be user, assistant, or system")
        item = {"role": role, "content": str(content), "language": language,
                "timestamp": datetime.now(timezone.utc).isoformat()}
        with self._lock:
            self._contexts[session_id].append(item)
        return item.copy()

    def get_context(self, session_id: str):
        with self._lock:
            return [item.copy() for item in self._contexts.get(session_id, [])]

    def clear(self, session_id: str):
        with self._lock:
            self._contexts.pop(session_id, None)

    def summarize(self, session_id: str, max_chars: int = 1000) -> str:
        messages = self.get_context(session_id)
        summary = " | ".join(f'{m["role"]}: {m["content"]}' for m in messages)
        return summary[-max_chars:]