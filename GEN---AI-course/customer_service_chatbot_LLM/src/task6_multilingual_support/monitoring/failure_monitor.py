from collections import deque
from datetime import datetime, timezone

class FailureMonitor:
    def __init__(self, max_events=1000):
        self.events = deque(maxlen=max_events)

    def record(self, component, error, metadata=None):
        event = {"component": str(component), "error": str(error),
                 "metadata": metadata or {},
                 "timestamp": datetime.now(timezone.utc).isoformat()}
        self.events.append(event)
        return event

    def count(self):
        return len(self.events)

    def recent(self, limit=20):
        return list(self.events)[-limit:]