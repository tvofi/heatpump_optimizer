"""B4a (BAD): write a per-operation value into a long-lived shared object inside
an async method, ahead of its awaits: _solve_tail stamps this solve's start time
and price vector into self._current_action (the dict the sensors, the arbiter
and boost all read) before the what-ifs it awaits, so any reader that runs
during an await sees a half-updated action.
"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _lib import COORD, read, write, replace_once

s = read(COORD)
s = replace_once(s, '''        _schedule_next_cycle(self)
''', '''        _schedule_next_cycle(self)
        self._current_action["solve_started_at"] = record.inputs.start_time.isoformat()
        self._current_action["solve_prices"] = list(record.inputs.forecast.prices)
''')
write(COORD, s)
