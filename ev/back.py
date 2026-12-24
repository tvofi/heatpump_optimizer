"""A step's displace equal to the last one recorded, after a tick's send that outlasts its own step.

usage: back.py <tests/features_actuation.py of the reviewed head>, PYTHONPATH naming the tree under test.
Calls 1 to 10 are the cycle's, in step 0. Call 11 is the first of the tick at minute 15; here it lasts to minute 30.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from slicer import load  # noqa: E402

g = load(sys.argv[1], ["_wh_run", "_WH_D", "_WH_F", "_as"])
SET = "mqtt:ecl110/displace/set"
SLOW = tuple(int(x) or None for x in sys.argv[2].split(",")) if len(sys.argv) > 2 else (None, 11, 12, 13)
CASES = (("2 9 2 2, a value that returns", [2.0, 9.0, 2.0, 2.0]), ("2 9 5 5, none returns", [2.0, 9.0, 5.0, 5.0]))
for name, d in CASES[: int(sys.argv[3]) if len(sys.argv) > 3 else 2]:
    g["_WH_D"][:] = d
    for topics, cfg in (("both topics", {}), ("set topic alone", {"ecl110_command_topic": ""})):
        for slow in SLOW:
            sent, cycle, _ = g["_as"](g["_wh_run"], jumps={slow: 30} if slow else {}, ticks=60, start=(14, 50), **cfg)
            rows = [(round(m, 1), v) for m, k, v in sent if k == SET]
            wrong = 0
            for minute in range(32, 45):
                stood = [v for m, v in rows if m <= minute + 0.5]
                wrong += stood[-1] != d[2]
            print(f"{name:30} {topics:16} slow call {slow}: wrong {wrong:2} of 13 minutes of step 2; cycle sends {len(cycle)}; {rows}")
