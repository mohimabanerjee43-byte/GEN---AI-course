from time import perf_counter

class LatencyMonitor:
    def __init__(self):
        self.samples = []

    def measure(self, function, *args, **kwargs):
        start = perf_counter()
        try:
            result = function(*args, **kwargs)
            return result
        finally:
            self.samples.append(perf_counter() - start)

    @property
    def average_seconds(self):
        return sum(self.samples) / len(self.samples) if self.samples else 0.0

    @property
    def last_seconds(self):
        return self.samples[-1] if self.samples else 0.0