"""settled.py LO HI: the "settled" house of valve_store._settled_groups at a tank level, random houses of rh.py behind a valve: how far the plant's own short step moves it (K/h). cwd = tree."""
from rh import *
import json, collections
from dataclasses import replace
lo, hi = int(sys.argv[1]), int(sys.argv[2]); worst = collections.defaultdict(list); err = collections.Counter(); dig = []
for t in range(lo, hi):
    rng = np.random.default_rng([31, t]); label, p = house(rng, valves=("manual",), bent=.7); p = replace(p, internal_gains=0., tank_room_temp=20.) if hasattr(p, "tank_room_temp") else p
    m = tm.ThermalModel(p); s = state(rng, p); out = float(rng.uniform(-12, 8)); w = (out, 0., 0., 0.)
    try:
        c = vs._valve_draw_circuits(m, s, 0., 0., 0.); bend = any(x.bend for x in c)
        for level in (28., 35., 45., 55.):
            st, q = vs._settled_groups(m, s, w, c, level); st = replace(st, buffer_tank_temperature=level, outdoor_temperature=out)
            n = m.simulate_step(st, 0., out, dt_hours=.01, hour_of_day=2.)
            F = [f for f in ("room_temperature", "slab_temperature", "upper_floor_temperature", "lower_floor_temperature", "zone_temperatures", "zone_slab_temperatures") if getattr(st, f) is not None]
            d = max(float(np.max(np.abs(np.atleast_1d(getattr(n, f)) - np.atleast_1d(getattr(st, f)))) if np.size(getattr(st, f)) else 0.) for f in F) / .01
            worst["bent" if bend else "straight", label.split(",")[0].split()[0]].append((round(d, 4), t, level)); dig.append((round(q, 9), round(float(st.room_temperature), 9)))
    except Exception as e: err[f"{type(e).__name__} {e}"[:120]] += 1
for k, v in sorted(worst.items()): v.sort(); print(k, "cases", len(v), "median K/h", v[len(v)//2][0], "worst", v[-3:], "over 0.02:", sum(x[0] > .02 for x in v))
import hashlib; print("digest", hashlib.sha256(repr(dig).encode()).hexdigest()[:12], "errors", dict(err))
