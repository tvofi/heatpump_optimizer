"""r13_power_loop.py with a slow or a wrong meter, and with a cap on the pump's power.

Environment: METER_MIN (the meter reports every N minutes), STUCK_KW (what it reads whenever the pump runs),
ADD_KW (added to a running reading), CAP_KW with CAP_H ("a-b", the hours of day the cap is in force).
"""
import dataclasses
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import r13_power_loop as h  # noqa: E402

E = os.environ.get
N, STUCK, ADD, CAP = int(E("METER_MIN", "1")), float(E("STUCK_KW", "0")), float(E("ADD_KW", "0")), float(E("CAP_KW", "0"))
A, B = (int(x) for x in E("CAP_H", "0-24").split("-"))


def _set(self, kw):
    """What the arbiter's pass of this minute reads: the meter's last report, not the pump's draw."""
    self._minutes = getattr(self, "_minutes", -1) + 1
    if kw is not None and kw > 0.3:
        kw = STUCK or kw + ADD
    if kw is None or getattr(self, "_told", None) is None or self._minutes % N == 0:
        self._told = kw


h.Coord.power = property(lambda self: self._told, _set)
if CAP:
    plain = h.solve_inputs

    def solve_inputs(**k):
        got = plain(**k)
        hours = [(k["start_time"] + h.timedelta(minutes=15 * i)).hour for i in range(len(k["prices"]))]
        on = np.array([(A <= x < B) if A < B else (x >= A or x < B) for x in hours])
        return dataclasses.replace(got, limits=dataclasses.replace(got.limits, power_caps_extra=np.where(on, CAP, 99.0)))
    h.solve_inputs = solve_inputs

if __name__ == "__main__":
    sys.exit(h.main())
