"""The kind home 40 belongs to, drawn on purpose: an on/off pump (random_homes.py's `cycle` lead) asked for its maximum in 60 to 90 % of the
half hours, all else drawn as random_homes.py draws it. Each case twice, from a stored scale and from the configured one.
args: first case, one past the last, output file, [lead: cycle|heat], [max: lowest share at the maximum, 0.6]. Real coordinator. Run with PYTHONPATH of one tree."""
import json, sys
import numpy as np
LO, HI, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
LEAD = sys.argv[4] if len(sys.argv) > 4 else "cycle"
LEAST = float(sys.argv[5]) if len(sys.argv) > 5 else 0.6
sys.argv = ["random_homes.py", "0", "0", "/dev/null", "real"]
import random_homes as rh  # noqa: E402
from real_house import RealHouse  # noqa: E402
plain = rh.draw_case


def draw_case(case):
    c, g = plain(case // 2), np.random.default_rng(400000 + case // 2)
    c.update(lead=LEAD, space_asks="max", share=float(g.uniform(LEAST, min(0.95, LEAST + 0.3))), start="earlier" if case % 2 else "configured")
    if c["hot"] == "own":
        c["hot"] = "heat"
    return c


rh.draw_case = draw_case
with open(OUT, "w", encoding="utf-8") as out:
    for case in range(LO, HI):
        out.write(json.dumps(rh.run(case, RealHouse)) + "\n")
        out.flush()
