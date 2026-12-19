class Interval:
    def __init__(self, start, end):
        self.start, self.end = start, end


class Learners:
    def __init__(self):
        self._last_sample = None
        self.a = self.b = 0.0

    def _close_interval(self, now):
        prev, self._last_sample = self._last_sample, now
        return None if prev is None else Interval(prev, now)

    def learn_a(self, interval):
        if interval is not None:
            self.a += interval.end - interval.start

    def learn_b(self, interval):
        if interval is not None:
            self.b += interval.end - interval.start

    def cycle(self, now):
        interval = self._close_interval(now)
        self.learn_a(interval)
        self.learn_b(interval)
