"""The delta reviewer's own homes: one duty reads wrong, the other right; one row an interval, the real coordinator (real_house.py), no heat meter.
Heating delivers the heat the plan priced at a true scale, unless said otherwise. Kinds (none of them the builder's):
  summer_only   hot water by the pump in summer alone, at a power of its own; the winter's tank is an element's, off the meter
  booster       an element on the pump's meter joins some heating intervals in the cold and some hot-water ones
  other_source  a stove or the sun heats the tank: asked for hot water, the pump idles near its floor, or runs briefly
  own_duty      the pump turns to hot water (own power) by itself in a third of the heating asks, and to heating in a third of the hot-water asks
  missing       summer_only with the meter gone for 2 to 9 days at a time, a fifth of all days
  heat_echo     the other way round: heating draws what it is asked times a gain, hot water delivers the heat
  both_heat     null: both duties deliver, at one true scale
err: mean |log(scale/true)| over the heating asks of the last winter from its 10th day (heat_echo: over the hot water's asks);
thrown: times a cycle put the scale from within 0.05 of true to more than 0.10 from it. args: first, one past the last, output[, days of the last winter]"""
import json, math, sys
from datetime import timedelta
import numpy as np
LO, HI, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
LAST = int(sys.argv[4]) if len(sys.argv) > 4 else 60
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]
import m6  # noqa: E402
from real_house import RealHouse  # noqa: E402
TOP = m6.TOP
KINDS = ("summer_only", "booster", "other_source", "own_duty", "missing", "heat_echo", "both_heat")


def run(case):
    kind = KINDS[case % len(KINDS)]
    g, rng = np.random.default_rng(810000 + case), np.random.default_rng(820000 + case)
    pick = lambda *of: of[int(g.integers(len(of)))]
    c = {"kind": kind, "true": pick(0.7, 0.8, 0.88, 1.12, 1.25, 1.4), "own": pick(0.35, 0.55, 0.8), "gain": pick(0.9, 0.96, 1.04), "flat": pick(True, False),
         "a_day": pick(10, 20, 32), "hot_day": pick(2, 5), "sd": pick(0.01, 0.05, 0.15), "summer": int(g.integers(25, 80)), "restart": pick(0, 0, 9), "first": pick("winter", "summer")}
    h, true = RealHouse(case, TOP), c["true"]
    h.noise = c["sd"]
    seasons = ([("winter", 35)] if c["first"] == "winter" else []) + [("summer", c["summer"]), ("last", LAST)]
    err, thrown, path, day, gone = [], 0, [], 0, 0
    for season, days in seasons:
        for d in range(days):
            if c["restart"] and day and day % c["restart"] == 0:
                h.restart()
            if kind == "missing":
                gone = gone - 1 if gone else (int(rng.integers(2, 10)) if rng.random() < 0.045 else 0)
            heats = 0 if season == "summer" else c["a_day"]
            hots = (2 * c["hot_day"] if season == "summer" else 0 if kind in ("summer_only", "missing") else c["hot_day"])
            cold = rng.random() < 0.4
            for i in range(heats + hots):
                hot = i >= heats
                ask = (0.7 if c["flat"] and hot else float(rng.uniform(0.34, 0.86))) * TOP
                right, own = ask * h.scale / true, c["own"] * TOP
                drew = own if hot and kind not in ("heat_echo", "both_heat", "booster") else right
                if kind == "heat_echo" and not hot:
                    drew = c["gain"] * ask
                elif kind == "booster" and ((hot and rng.random() < 0.5) or (not hot and cold and rng.random() < 0.3)):
                    drew = right + 0.25 * TOP
                elif kind == "other_source" and hot:
                    drew = own * (0.25 if rng.random() < 0.6 else 1.0)
                elif kind == "own_duty" and rng.random() < 1 / 3:
                    drew = right if hot else own
                if season == "last" and d >= 10 and hot == (kind == "heat_echo"):
                    err.append(abs(math.log(h.scale / true)))
                was, now = abs(math.log(h.scale / true)), m6.T0 + timedelta(days=day, minutes=30 * i)
                if gone:
                    silent(h, now, ask, hot)
                else:
                    h.cycle(now, ask, min(drew, TOP), hot)
                thrown += was < 0.05 and abs(math.log(h.scale / true)) > 0.10
            day += 1
            if day % 10 == 0:
                path.append(round(h.scale, 2))
    e = {k: round(getattr(h.cop, k).echo, 3) for k in ("echo", "echo_hot") if getattr(getattr(h.cop, k, None), "echo", None) is not None}
    return {"case": case, **c, "err": round(float(np.mean(err)), 4), "thrown": thrown, "end": round(h.scale, 3), "found": e, "folds": h.folds, "verdict": h.cop.scale_response, "path": path}


def silent(h, now, ask, hot):
    """A cycle with no meter reading."""
    import homeassistant.util.dt as dt
    from heatpump_optimizer import draw_range as dr
    split = (0.0, ask) if hot else (ask, 0.0)
    h.c._current_action, h.c._measured_power = {"power": split[0], "dhw_power": split[1]}, None
    real, dt.now = dt.now, lambda: now
    try:
        dr.fold(h.c._accuracy.draw, None, split, h.p, frozen=False, distorted=False, defrost=False)
        h.L._learn_cop(h.c._accuracy.draw)
    finally:
        dt.now = real


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing
    with ProcessPoolExecutor(3, multiprocessing.get_context("fork")) as ex, open(OUT, "w", encoding="utf-8") as out:
        for r in ex.map(run, range(LO, HI)):
            out.write(json.dumps(r) + "\n"); out.flush()
