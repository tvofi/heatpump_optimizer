"""A random search over installs without a heat reading, one row an interval, both trees on the same draws of chance: what the learned scale costs them.
Each case draws the heating (heat: the pump delivers the heat the plan priced, at its own true scale; power: it draws the power asked times its
meter's gain; cycle: it delivers the heat through its own thermostat, 5 K over the water between it and the house, minute by minute), the hot water (heat, power, or
at the pump's own power), the asks (moving, flat, some at the maximum, the steps the real plan gave a tank), seasons, restarts, the scatter of the
draw, how far the entered curve is off in cold against warm weather, and the scale it starts from (configured, or what an earlier release had left).
The figure: over every interval, the mean of |log(scale in force / the scale that is true of that interval)|, weighted by its ask. True of a pump
that draws what it is asked is the configured scale, 1.0; an interval at the pump's own power has none and is left out.
args: first case, one past the last, output file (one line a case: the two trees are joined by cmp_fuzz.py), and real: the real coordinator (real_house.py)"""
import json, math, sys
from datetime import timedelta
import numpy as np
LO, HI, OUT, REAL = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], "real" in sys.argv[4:]
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]  # its own command line, a run of no days
import m6  # noqa: E402

PLAN, TOP = m6.PLANS, m6.TOP


def draw_case(case):
    g = np.random.default_rng(7000 + case)
    pick = lambda *of: of[int(g.integers(len(of)))]
    lead = pick("heat", "heat", "cycle", "power")
    c = {"lead": lead, "hot": pick("heat", "heat", "own", "power") if lead != "power" else pick("power", "power", "own"),
         "true": pick(0.7, 0.8, 0.9, 1.0, 1.15, 1.3), "gain": pick(0.9, 0.95, 1.02, 1.1), "own": pick(0.3, 0.5, 0.8),
         "space_asks": pick("moving", "moving", "flat", "max"), "hot_asks": pick("moving", "flat", "max", "plan180", "plan300"),
         "share": float(g.uniform(0.2, 0.9)), "litres": pick(50.0, 120.0, 200.0, 300.0), "restart": pick(0, 0, 1, 5, 13, 24, 33),
         "curve": pick(0.0, 0.0, 0.08, 0.15, 0.25), "a_day": pick(8, 16, 26, 36), "hot_day": pick(0, 2, 4, 8, 12), "sd": pick(0.005, 0.02, 0.02, 0.1, 0.2, 0.3)}
    first = pick("winter", "summer")
    c["seasons"] = [(first, int(g.integers(20, 100))), ("summer" if first == "winter" else "winter", int(g.integers(20, 100))), ("winter", 45)]
    c["start"] = pick("configured", "configured", "earlier")
    return c


def start_of(c):
    """What main had left: the true one where the pump delivers the heat, a clamp or half the way there where it draws what it is asked."""
    if c["start"] == "configured":
        return 1.0
    return c["true"] if c["lead"] != "power" else (1.6 if c["gain"] < 1.0 else 0.5) if c["restart"] % 2 else (1.3 if c["gain"] < 1.0 else 0.75)


def run(case, House=None):
    c = draw_case(case)
    m6.NOISE = c["sd"]
    h, k, day, path, err, weight, first_moved = (House or m6.House)(case), 0, 0, [], 0.0, 0.0, None
    if REAL:
        if start_of(c) != 1.0:
            h.updated(start_of(c))
    else:
        h.scale = start_of(c)
    air, cold = np.random.default_rng(90000 + case), 0.0
    e, on, band, cop = 0.0, False, c["litres"] * 1.163e-3 * 5.0, 3.5
    for season, days in c["seasons"]:
        for _ in range(days):
            if c["restart"] and day and day % c["restart"] == 0:
                h.restart()
            runs = c["a_day"] if season == "winter" else 0
            cold = 0.72 * cold + 0.69 * 5.0 * float(air.standard_normal())  # the day against its season: 5 K, three days long
            true = c["true"] * float(np.clip(1.0 + c["curve"] * cold / 10.0, 0.6, 1.5))  # the entered curve is off by that much each 10 K
            for i in range(runs + c["hot_day"]):
                hot = i >= runs
                if hot:
                    k += 1
                    asks = c["hot_asks"]
                    ask = float(PLAN[asks][k % len(PLAN[asks])]) if asks in PLAN else (0.7 if asks == "flat" else 1.0 if asks == "max" else float(h.rng.uniform(0.3, 0.8))) * TOP
                    kind = c["hot"]
                else:
                    ask = 0.5 * TOP if c["space_asks"] == "flat" else m6.ask_of(h, c["share"] if c["space_asks"] == "max" else 0.0)
                    kind = c["lead"]
                if kind == "cycle":
                    need, used = ask * h.scale * cop, 0.0
                    for _m in range(30):
                        on = True if e <= 0.0 else False if e >= band else on
                        e += ((TOP * cop * true if on else 0.0) - need) / 60
                        used += TOP / 30 if on else 0.0
                    e, drew = min(max(e, -band), 2 * band), used
                else:
                    drew = ask * h.scale / true if kind == "heat" else c["gain"] * ask if kind == "power" else c["own"] * TOP
                if kind != "own":
                    err += ask * abs(math.log(h.scale / (1.0 if kind == "power" else true)))
                    weight += ask
                h.cycle(m6.T0 + timedelta(days=day, minutes=30 * i), ask, min(drew, TOP), hot)
            day += 1
            if day % 15 == 0:
                path.append(round(h.scale, 3))
    return {"case": case, **c, "err": round(err / max(weight, 1e-9), 4), "end": round(h.scale, 3), "folds": h.folds, "first": h.first, "path": path}


if __name__ == "__main__":
    House = None
    if REAL:
        from real_house import RealHouse as House
    with open(OUT, "w", encoding="utf-8") as out:
        for case in range(LO, HI):
            out.write(json.dumps(run(case, House)) + "\n")
            out.flush()
