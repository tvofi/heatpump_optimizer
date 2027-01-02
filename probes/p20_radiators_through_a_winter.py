"""P20: a heating season in a house whose pump delivers the heat asked, no heat reading: the entered COP is right at 7 C, and the model does not
know that the radiators' water gets hotter in the cold (the flow-curve COP is off, its default). Real coordinator, its model, stores and fold.
True COP: fraction x Carnot at the supply the emitters need. Weather: a Stockholm-like year, 4 K of scatter three days long, +-3 K in the day.
args: <supply at -15 C> <Carnot fraction> <first day of the year> <days> <seeds> [observed: the pump tells its defrosts] [flow: the flow-curve COP is on]"""
import math, sys
from datetime import datetime, timedelta, timezone
import numpy as np
sys.argv, ARGS = ["m6.py", "maximum", "0.8", "0", "0", "0"], sys.argv[1:]
import m6  # noqa: E402,F401
import homeassistant.util.dt as dt  # noqa: E402
from real_house import RealHouse, REAL_NOW  # noqa: E402
from heatpump_optimizer import draw_range as dr, thermal_model as tm  # noqa: E402
from heatpump_optimizer.defrost import in_frost_band  # noqa: E402
import heatpump_optimizer as pkg  # noqa: E402

NAME = pkg.__file__.split("/")[-4]
DESIGN, FRACTION, FIRST, DAYS, SEEDS = float(ARGS[0]), float(ARGS[1]), int(ARGS[2]), int(ARGS[3]), int(ARGS[4])


def supply(out):
    return 21.0 + (DESIGN - 21.0) * max(0.0, (21.0 - out) / 36.0) ** (1 / 1.3)


def true_cop(out):
    s = supply(out)
    return FRACTION * (s + 273.15) / max(s - out, 5.0)


for seed in range(1, SEEDS + 1):
    rng = np.random.default_rng(100 + seed)
    config = {"dhw_enabled": False, "heat_pump_cop_nominal": round(true_cop(7.0), 2)}
    if "flow" in ARGS:
        config["flow_curve_cop_enabled"] = True
    h = RealHouse(seed, 5.0, **config)
    model, front, err, weight, back, path, truths, worst, alarms = h.c._thermal_model, 0.0, 0.0, 0.0, [], [], [], [], []
    for d in range(DAYS):
        day = FIRST + d
        front = 0.75 * front + math.sqrt(1 - 0.75 ** 2) * 4.0 * rng.standard_normal()
        mean = 7.0 - 10.5 * math.cos(2 * math.pi * (day - 20) / 365.0) + front
        day_err, day_w = 0.0, 0.0
        for i in range(0, 48, 2):  # the pump runs every second half hour
            out = mean + 3.0 * math.sin(2 * math.pi * (i - 18) / 48.0)
            need = 0.19 * (17.0 - out) * float(rng.uniform(1.4, 2.2))  # kW of heat in a running half hour
            if need <= 0.0:
                continue
            law, was = model.compute_cop(out) / h.scale, h.scale
            ask = min(need / (law * h.scale), 5.0)
            truth = true_cop(out) / law
            drew = ask * h.scale / truth * (1 + 0.03 * rng.standard_normal())
            if ask < 1.0:
                continue  # under the pump's least power: it cycles, and the floor refuses the interval
            now = m6.T0 + timedelta(days=d, minutes=30 * i)
            h.c._current_state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=out, dhw_temperature=48.0)
            h.c._current_action, h.c._measured_power = {"power": ask, "dhw_power": 0.0}, min(drew, 5.0)
            dt.now = lambda now=now: now
            try:
                dr.fold(h.c._accuracy.draw, min(drew, 5.0), (ask, 0.0), h.p, frozen=False, distorted=False, defrost=False)
                h.L._learn_cop(h.c._accuracy.draw)
            finally:
                dt.now = REAL_NOW
            why = h.L.measured_cop.refusal
            h.why[why] = h.why.get(why, 0) + 1
            if h.scale == 1.0 and abs(math.log(was)) > 0.06:
                alarms.append((d, round(mean, 1), round(was, 3), round(truth, 3)))
            e = ask * abs(math.log(h.scale / truth))
            err, weight, day_err, day_w = err + e, weight + ask, day_err + e, day_w + ask
        if day_w:
            worst.append((round(day_err / day_w, 3), d))
        if d % 15 == 14:
            path.append(f"{h.scale:.2f}/{truths[-1] if truths else 0:.2f}")
        truths.append(true_cop(mean) / (model.compute_cop(mean) / h.scale))
    top = sorted(worst, reverse=True)[:6]
    print(NAME, f"radiators {DESIGN:.0f} C at -15, seed {seed}, true/model at 12, 7, 0, -7, -15 C {[round(true_cop(t) / (model.compute_cop(t) / h.scale), 2) for t in (12, 7, 0, -7, -15)]}: "
          f"mean error of the COP priced {err / weight:.3f}, worst days {top}; the scale thrown back to 1.0 (day, its mean C, scale before, true) {alarms}; each 15 days scale/true {path}; "
          f"folds {h.folds}, refusals {h.why}{m6.watch(h)}", flush=True)
