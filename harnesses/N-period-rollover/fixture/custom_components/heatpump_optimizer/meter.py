class Meter:
    def __init__(self):
        self.day, self.total, self.open_kwh, self.days = "", 0.0, 0.0, []
    def observe(self, when, kwh):
        day = when.date().isoformat()
        if day != self.day:
            self._close()
            self.day = day
            self.open_kwh = 0.0
        self.open_kwh += kwh
    def _close(self):
        self.days.append(self.open_kwh)
    def note(self, when):
        if when.date().isoformat() == self.day:
            return
        self.day = when.date().isoformat()
