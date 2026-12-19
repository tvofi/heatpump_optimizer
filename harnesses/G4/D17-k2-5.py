# Lens-2 harness for D17-k2-5. Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k2-5.py
# Promise (strings.json config.step.temperature.data_description.max_temperature):
# "Priced the same way as the minimum, and just as firm at any real price."
# Own metric: mirrored firmness. Same house (questionnaire radiators, one zone), comfort
# day = night = 21, min 20.5, max 21.5 (each bound 0.5 K from target). Three daytime
# hours (12-14) carry a price that rewards breaching one bound by the same
# differential D = 1+X against the 1.0 base: ceiling arm price -X (heat bought cheaper),
# floor arm price 2+X (heat avoided dearer). Metric: ceiling_over = max(T - max_temp),
# floor_under = max(daytime floor - T) over the published plan, K. "Just as firm"
# predicts ceiling_over <= floor_under (overshooting also needs power, undershoot only coasting).
import os, sys, asyncio
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round12/D17/k2"))
import c_rig as rig  # flow walk + coordinator build + in-process solve (infrastructure only)
import numpy as np
from datetime import timedelta

def prices(kind, X):
    out = []
    for h in range(50):
        t = rig.NOW + timedelta(hours=h - 2)
        p = 1.0
        if t.hour in (12, 13, 14):
            p = -X if kind == "dip" else (2.0 + X if kind == "spike" else 1.0)
        out.append({"total": p, "starts_at": t.isoformat(), "level": "NORMAL"})
    return out

d0, o0 = asyncio.run(rig.walk(path="describe", quest={"lower_floor_emitter": "radiators"}))
RAD = {k: o0[k] for k in ("house_thermal_mass", "house_heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer")}
TEMP = {"min_temperature": 20.5, "max_temperature": 21.5, "comfort_temp_day": 21.0,
        "comfort_temp_night": 21.0, "target_temperature": 21.0}
for cw in (1.0, 5.0):
    for X in (0.0, 0.5, 2.0, 5.0):
        row = []
        for kind in ("dip", "spike"):
            data, options = asyncio.run(rig.walk(path="thermal", temp=TEMP, thermal={**RAD, "comfort_weight": cw}))
            _h, _e, c = rig.build(data, options, price_kind="flat")
            c._prices = prices(kind if X else "flat", X)
            reason, res, T, P, hrs, pr = rig.solve(c)
            cfg = c._ctx._opt_config
            if kind == "dip":
                row.append(max(0.0, float(T.max()) - cfg.max_temp))
            else:
                fl = np.array([cfg.get_temp_bounds(t.hour + t.minute / 60.0, t)[0] for t in res.timestamps])
                day = np.array([7 <= t.hour < 22 for t in res.timestamps])
                row.append(max(0.0, float((fl - T)[day].max()))); tmin = float(T[day].min())
        print(f"RESULT cw{int(cw)}_D{1+X:g}: ceiling_over={row[0]:.3f} K floor_under={row[1]:.3f} K (spike-arm day Tmin={tmin:.3f})")
