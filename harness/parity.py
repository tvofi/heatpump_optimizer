"""parity.py dump <file>: from a tree root, every trajectory of the plants below. parity.py diff <a> <b>: the largest difference, K or kW, and how many tracks differ at all."""
import sys, pickle, os
A = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np
if A[0] == "diff":
    a, b = (pickle.load(open(f, "rb")) for f in A[1:3])
    assert a.keys() == b.keys(), (len(a), len(b))
    worst, moved, n, bycase = 0.0, 0, 0, {}
    for k in a:
        assert a[k].keys() == b[k].keys(), k
        for t in a[k]:
            x, y = a[k][t], b[k][t]
            assert (x is None) == (y is None), (k, t)
            if x is None: continue
            assert x.shape == y.shape, (k, t); n += 1
            d = float(np.max(np.abs(x - y), initial=0.0)); moved += not np.array_equal(x, y)
            worst = max(worst, d); bycase[k[0]] = max(bycase.get(k[0], 0.0), d)
    print(f"{len(a)} runs, {n} tracks: largest difference {worst:.3e}; not equal to the bit: {moved}")
    ref = [k for k in a if np.any(a[k].get("refused") if a[k].get("refused") is not None else 0)]
    print("runs in which the plant refused heat:", len(ref), "of plants", sorted({k[0] for k in ref}))
    bs = max((float(np.max(np.abs(v["step_room"] - v["room"][0]))) for v in b.values() if "step_room" in v), default=0)
    as_ = max((float(np.max(np.abs(v["step_room"] - v["room"][0]))) for v in a.values() if "step_room" in v), default=0)
    print(f"batch against the scalar walk, room, K: {as_:.3e} in the first tree, {bs:.3e} in the second")
    sys.exit()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plants_probe as P
from dataclasses import replace, fields
tm = P.tm; W = tm.WeatherSeries
names = {f.name for f in fields(tm.ThermalParameters)}
def var(p, **k):
    assert set(k) <= names, set(k) - names
    return replace(p, **k)
cases = {n: P.params(n) for n in P.PLANTS}
for n in ("slab_1z", "two_zone", "valve_1z", "valve_2z", "groups_3"):
    p = cases[n]
    cases[n + "+partload"] = var(p, cop_partload_derate=0.15)
    cases[n + "+carnot"] = var(p, cop_flow_carnot=True)
    cases[n + "+outlet"] = var(p, cop_flow_carnot=True, pump_max_outlet_c=45.0, charge_offset_space_k=5.0)
    cases[n + "+light"] = var(p, room_thermal_mass=1.5, slab_thermal_mass=0.8)
    cases[n + "+curve"] = var(p, flow_curve_cop=True)
for n in ("valve_1z", "valve_2z"):
    cases[n + "+wood"] = var(cases[n], wood_tank_volume=500.0, two_tank_mode="on") if {"wood_tank_volume", "two_tank_mode"} <= names else cases[n]
rng = np.random.default_rng(7); n = 48; h = np.arange(n) * 0.25
sky = {
  "cold": dict(outdoor_temps=-8 + 4 * np.sin(h / 4), wind_speeds=3 + 2 * np.cos(h), precipitation=np.where(h % 5 < 1, 1.0, 0.0), solar_radiation=np.clip(300 * np.sin(h / 4), 0, None), humidity=np.full(n, 85.0)),
  "mild": dict(outdoor_temps=8 + 3 * np.sin(h / 3), external_heat_kw=np.where(h > 6, 2.0, 0.0), solar_radiation=np.full(n, 150.0)),
  "hot": dict(outdoor_temps=26 + 3 * np.sin(h / 3), wind_speeds=np.ones(n), precipitation=np.zeros(n), solar_radiation=np.full(n, 400.0)),
}
base = np.clip(3 + 3 * np.sin(h), 0, None)
plans = {"idle": np.zeros((1, n)), "one": base[None], "gradient": np.vstack([base, base + 1e-3 * np.eye(n)]), "summer": 1e-3 * np.vstack([np.zeros(n), np.eye(n)]),
         "hard": np.vstack([np.full(n, 6.0), np.full(n, 25.0), np.where(h > 5, 40.0, 0.0)]), "random": rng.uniform(0, 7, (5, n)) * (rng.uniform(size=(5, n)) > 0.4)}
out = {}
for name, p in cases.items():
    for sn, s in sky.items():
        k = len(p.zones)
        w = W(**s)
        for extra in ("", "rooms", "below", "dhw"):
            ww = w if not extra else replace(w, room_heat_kw=np.full((n, k), 0.3)) if extra == "rooms" else replace(w, store_below_kw=np.full(n, 0.5)) if extra == "below" else replace(w, dhw_power_kw=np.where(h < 2, 2.0, 0.0))
            for pn, plan in plans.items():
                if extra and pn not in ("gradient", "random"): continue
                for held in (True, False):
                    for full in (True, False):
                        m = tm.ThermalModel(p); st = tm.ThermalState(room_temperature=20.5, slab_temperature=23.0, upper_floor_temperature=20.5, lower_floor_temperature=20.0, buffer_tank_temperature=38.0, wood_tank_temperature=45.0 if "wood" in name or "combi" in name else None)
                        r = m.simulate_trajectory_batch(st, plan, ww, valve_targets=np.where(h > 8, 22.0, 20.0) if sn == "mild" else None, step_hours=h % 24, held=held, full_tracks=full)
                        d = {t: None if v is None else np.array(v) for t, v in r.items()}
                        if held and full and pn in ("one", "idle") and not extra:
                            x, room = st, [st.room_temperature]
                            for i in range(n):
                                g = lambda a, z=0.0: z if s.get(a) is None else float(s[a][i])
                                x = m.simulate_step(x, float(plan[0, i]), g("outdoor_temps"), g("wind_speeds"), g("precipitation"), g("solar_radiation"), 0.25, g("external_heat_kw"),
                                    (22.0 if h[i] > 8 else 20.0) if sn == "mild" else None, g("humidity", None), float(h[i])); room.append(x.room_temperature)
                            d["step_room"] = np.array(room)
                        out[(name, sn, extra, pn, held, full)] = d
pickle.dump(out, open(A[1], "wb")); print(len(cases), "plants,", len(out), "runs")
