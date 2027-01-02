"""The kind case 50023 belongs to: the pump delivers the heat asked for heating and makes hot water at a power of its own (random_homes.py's heat/own).
A winter, a summer of hot water alone, a long second winter: the error of the scale in the second winter, from its tenth day on, and whether the scale stands at the
configured one with a finding. args: first case, one past the last, output file, [trace]. Real coordinator. PYTHONPATH of one tree."""
import json, math, sys
from datetime import timedelta
import numpy as np
LO, HI, OUT, TRACE = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], "trace" in sys.argv[4:]
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]
import m6  # noqa: E402
from real_house import RealHouse  # noqa: E402
TOP = m6.TOP


def run(case):
    g = np.random.default_rng(600000 + case)
    pick = lambda *of: of[int(g.integers(len(of)))]
    c = {"true": pick(0.7, 0.8, 0.9, 1.15, 1.3), "own": pick(0.3, 0.5, 0.8), "hot_asks": pick("moving", "flat", "max"), "a_day": pick(8, 16, 26, 36),
         "hot_day": pick(2, 4, 8), "sd": pick(0.02, 0.1, 0.2), "summer": int(g.integers(20, 90)), "restart": pick(0, 0, 7)}
    h, err, day, path, held, last, rng = RealHouse(case, TOP), [], 0, [], 0, [], np.random.default_rng(case)
    h.noise = c["sd"]
    for season, days in (("winter", 40), ("summer", c["summer"]), ("winter2", 60)):
        for d in range(days):
            if c["restart"] and day and day % c["restart"] == 0:
                h.restart()
            runs = 0 if season == "summer" else c["a_day"]
            for i in range(runs + c["hot_day"]):
                hot = i >= runs
                if hot:
                    ask = (0.7 if c["hot_asks"] == "flat" else 1.0 if c["hot_asks"] == "max" else float(rng.uniform(0.3, 0.8))) * TOP
                    drew = c["own"] * TOP
                else:
                    ask = float(rng.uniform(0.34, 0.86)) * TOP
                    drew = ask * h.scale / c["true"]
                    if season == "winter2" and d >= 10:
                        err.append(abs(math.log(h.scale / c["true"])))
                h.cycle(m6.T0 + timedelta(days=day, minutes=30 * i), ask, min(drew, TOP), hot)
            day += 1
            if season == "winter2" and d >= 10:
                e = getattr(h.cop, "echo", None)
                held += e is not None and e.echo is not None
                last.append(h.scale)
            if day % 10 == 0:
                path.append(round(h.scale, 2))
                if TRACE:
                    e = getattr(h.cop, "echo", None)
                    print(season, day, round(h.scale, 3), e and {k: round(v, 3) if isinstance(v, float) else v for k, v in vars(e).items()}, flush=True)
    return {"case": case, **c, "err": round(float(np.mean(err)), 4), "held_days": held, "end": round(h.scale, 3), "path": path}


with open(OUT, "w", encoding="utf-8") as out:
    for case in range(LO, HI):
        out.write(json.dumps(run(case)) + "\n")
        out.flush()
