"""B4b (BAD): the same per-operation value stashed as a NEW coordinator
attribute (declared in _init_runtime_state, overwritten each solve while its
record is built, before the await) -- the shape the attr census is built to see.
"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _lib import COORD, read, write, replace_once

s = read(COORD)
s = replace_once(s, '''        self._weather_outage_cycles: int = 0
''', '''        self._weather_outage_cycles: int = 0
        self._solve_prices: list[float] = []
''')
s = replace_once(s, '''        ctx = getattr(self, "_ctx", self)
        n = len(horizon.prices)
''', '''        ctx = getattr(self, "_ctx", self)
        n = len(horizon.prices)
        self._solve_prices = list(horizon.prices)
''')
write(COORD, s)
