from collections import deque
class Window:
    def __init__(self):
        self.rows = deque(maxlen=96)
        self.days = set()
        self.by_zone = {}
    def add(self, day, zone, v):
        self.rows.append(v)
        self.days.add(day)
        self.days = {d for d in self.days if d >= day}
        self.by_zone[zone] = v
