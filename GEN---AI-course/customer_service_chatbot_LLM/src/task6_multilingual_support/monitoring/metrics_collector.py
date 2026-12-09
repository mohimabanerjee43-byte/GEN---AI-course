from collections import Counter

class MetricsCollector:
    def __init__(self):
        self.counters = Counter()
        self.values = {}

    def increment(self, name, amount=1):
        self.counters[str(name)] += amount
        return self.counters[str(name)]

    def observe(self, name, value):
        self.values.setdefault(str(name), []).append(float(value))

    def snapshot(self):
        return {"counters": dict(self.counters),
                "values": {k: list(v) for k, v in self.values.items()}}