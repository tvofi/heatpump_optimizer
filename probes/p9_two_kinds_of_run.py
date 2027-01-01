"""P9: one verdict for two kinds of run. A house whose space heating is heat-led (a set-point drives it: the pump delivers the heat the plan
priced, true scale 0.8 or 0.9, configured 1.0) and whose hot water is made by the pump's own programme, at its own power whatever the plan asks.
Power meter, no heat reading. Real coordinator, draw_range.fold, _learn_cop.
order 'summer': installed in the hot-water season (60 days of hot water alone), then 60 days of heating (with hot water beside it).
order 'winter': 60 days of heating first, then 120 days of hot water alone.
args: order, true scale of the space heating, own hot-water power over the ask (comma list), hot water kind own|heat|power|plan
(plan: the asks the real plan gave a 180 litre tank over two summer days at spot prices, the pump drawing share x 2.4 kW whatever is asked)"""
import sys
from datetime import datetime, timedelta, timezone
import numpy as np
import homeassistant.util.dt as dt
from plants import _t2_coord
from harness import learners_of
from heatpump_optimizer import draw_range as dr, thermal_model as tm
import heatpump_optimizer as pkg

order, TRUE, shares = sys.argv[1], float(sys.argv[2]), [float(x) for x in sys.argv[3].split(",")]
KIND = sys.argv[4] if len(sys.argv) > 4 else "own"
real, T0 = dt.now, datetime(2027, 1, 5, tzinfo=timezone.utc)
name = pkg.__file__.split("/")[-4]
PLAN180 = [0.72, 0.36, 0.49, 0.36, 0.36, 1.13, 0.36, 0.42, 0.61, 0.92, 0.46, 0.59, 1.32, 0.36, 0.49, 0.36, 0.36, 1.13, 0.36, 0.42, 0.61, 0.92, 0.46, 0.59]
DHW_A_DAY, SPACE_A_DAY = 12 if KIND == "plan" else 4, 26


def run(share, seed=1):
    c = _t2_coord(dhw_enabled=True, heat_pump_power_entity="sensor.kw")
    L, p, rng, path = learners_of(c), c._thermal_params, np.random.default_rng(seed), []
    top = float(p.max_electrical_power)
    phases = [("dhw", 60), ("heat", 60)] if order == "summer" else [("heat", 60), ("dhw", 120)]
    day, marks = 0, []
    for phase, days in phases:
        for _ in range(days):
            space_runs = SPACE_A_DAY if phase == "heat" else 0
            for i in range(space_runs + DHW_A_DAY):
                hot = i >= space_runs
                out = -8.0 if phase == "heat" else 16.0
                if hot:
                    ask = PLAN180[(day * DHW_A_DAY + i - space_runs) % 24] if KIND == "plan" else 0.8 * top
                    draw = {"own": share * 0.8 * top, "power": share * ask, "heat": ask * L.cop_scale / TRUE, "plan": share * 2.4}[KIND]
                else:
                    ask = float(rng.uniform(3.0, 7.0) / c._thermal_model.compute_cop(out))
                    draw = ask * L.cop_scale / TRUE
                draw *= 1 + 0.02 * rng.standard_normal()
                c._current_state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=out, dhw_temperature=48.0)
                split = (0.0, ask) if hot else (ask, 0.0)
                c._current_action, c._measured_power = {"power": split[0], "dhw_power": split[1]}, draw
                dt.now = lambda now=T0 + timedelta(days=day, minutes=30 * i): now
                dr.fold(c._accuracy.draw, draw, split, p, frozen=False, distorted=False, defrost=False)
                L._learn_cop(c._accuracy.draw)
                dt.now = real
            day += 1
            if day % 10 == 0:
                path.append(round(L.cop_scale, 3))
        marks.append((phase, L.measured_cop.scale_response, dr.ask_evidence(c._accuracy.draw)))
    return path, marks, "samples", L.cop_samples


for share in shares:
    print(name, order, "first; space heat-led, true", TRUE, "; hot water", KIND, "at", share, "of its ask: scale each 10 days", *run(share), flush=True)
