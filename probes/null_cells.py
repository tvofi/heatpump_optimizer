"""Null control of the reviewer's own: homes whose scale is right, over a season in the real coordinator, every stored value and every fold compared between trees.
Arms: on/off (a thermostat's cycling) and modulating; a power meter alone, a heat meter beside it, a measured COP, no meter; the configured scale right (true 1.0) or
a learned one (0.8) stored by v12.0.0. Output: one JSON a cell, learner payload without `updated_at` and without the watch's own record, and the interval's space power."""
import json, sys
from datetime import timedelta
import numpy as np
OUT = sys.argv[1]
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]
import m6  # noqa: E402
import homeassistant.util.dt as dt  # noqa: E402
from real_house import RealHouse, REAL_NOW  # noqa: E402
from heatpump_optimizer import draw_range as dr, thermal_model as tm  # noqa: E402

METERS = {"power": {}, "heat": {"heat_pump_thermal_power_entity": "sensor.heat"}, "cop": {"heat_pump_cop_entity": "sensor.cop"}}
rows = {}
for meter, extra in METERS.items():
    for kind in ("modulating", "onoff"):
        for true in (1.0, 0.8):
            for litres in (100.0, 300.0) if kind == "onoff" else (0.0,):
                h = RealHouse(7, 3.0, **extra)
                if true != 1.0:
                    h.updated(true)
                rng, e, on, path, space = np.random.default_rng(31), 0.0, False, [], []
                band, cop = litres * 1.163e-3 * 5.0, 3.5
                for i in range(25 * 30):
                    if i and i % 210 == 0:
                        h.restart()
                    hot = i % 30 >= 26
                    ask = float(rng.uniform(0.34, 0.86) * 3.0)
                    if kind == "onoff" and not hot:
                        need, used = ask * h.scale * cop, 0.0
                        for _ in range(30):
                            on = True if e <= 0 else False if e >= band else on
                            e += ((3.0 * cop * true if on else 0.0) - need) / 60
                            used += 0.1 if on else 0.0
                        drew = used
                    else:
                        drew = ask * h.scale / true
                    drew = min(drew * (1 + 0.02 * rng.standard_normal()), 3.0)
                    split = (0.0, ask) if hot else (ask, 0.0)
                    h.c._current_state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=8.0, dhw_temperature=48.0, buffer_tank_temperature=38.0)
                    h.c._current_action, h.c._measured_power = {"power": split[0], "dhw_power": split[1]}, drew
                    if meter == "heat":
                        h.L.flow_bias.heat_output_kw = ask * h.scale * 3.5
                    now = m6.T0 + timedelta(days=i // 30, minutes=30 * (i % 30))
                    dt.now = lambda now=now: now
                    try:
                        dr.fold(h.c._accuracy.draw, drew, split, h.p, frozen=False, distorted=False, defrost=False)
                        h.L._learn_cop(h.c._accuracy.draw)
                        space.append(h.c._interval_space_power())
                    finally:
                        dt.now = REAL_NOW
                    path.append(h.scale)
                doc, tracked = h.documents()
                doc.pop("updated_at", None)
                echo = doc["measured_cop"].pop("echo", None)
                rows[f"{meter}/{kind}/{true}/{litres:.0f}"] = {"doc": doc, "tracked": tracked, "path": path, "space": space, "echo": echo and echo.get("echo")}
with open(OUT, "w") as f:
    json.dump(rows, f, sort_keys=True, default=str)
