"""Per-seed basin probe for the DHW path's first space multi-start (D0-s1-01).

Run from a checkout root: PYTHONPATH=tests/hastub python3 probe.py <repo>
Records the first _multi_start_minimize call that has args (the DHW path's
space solve), then refines each production candidate and each thermostat
anchored candidate ALONE, printing the refined objective per seed.
"""
import os, sys, time, pickle
repo = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(repo, "tests"))
sys.path.insert(0, os.path.join(repo, "custom_components"))
import numpy as np
from unittest import mock
import golden
from profiles import solve_inputs, DT
import heatpump_optimizer.optimizer as m

REAL = m._multi_start_minimize
WOOD = dict(golden.SCENARIOS["wood_coil"])
CELLS = {
    "winter_typical": dict(two_zone=True, price_profile="winter_typical"),
    "winter_moderate": dict(two_zone=True, price_profile="winter_moderate"),
    "flat": dict(two_zone=True, price_profile="flat"),
    "flat-48h": dict(price_profile="flat", hours=48),
    "combi": dict(config_overrides={
        "mixing_valve_mode": "smart_write", "buffer_tank_volume": 504.0,
        "dhw_combi_tank_enabled": True, "combi_potable_volume_l": 40.0}),
    "priced-stops": dict(two_zone=True, opt_overrides={
        "cycling_cost": 0.5, "duty_switch_stop_probability": (0.3, 0.3),
        "duty_switch_off_seconds": (600.0, 600.0)}),
    "wood-coil": WOOD,
    "wood-coil-unsensed": dict(WOOD, state_overrides=dict(
        WOOD["state_overrides"], wood_tank_temperature=None)),
}
only = sys.argv[2:] or list(CELLS)


def record(spec):
    s = golden.make(dhw=True, **spec)
    o = s["optimizer"]
    first = {}
    real_base = o._compute_baseline_power

    def rec_ms(objective, candidates, bounds, *a, **kw):
        t = time.process_time()
        res = REAL(objective, candidates, bounds, *a, **kw)
        if "objective" not in first and kw.get("args"):
            first.update(objective=objective, candidates=list(candidates), bounds=bounds,
                         kw=dict(kw), x=np.asarray(res.x, float), cpu=time.process_time() - t)
        return res

    def rec_base(*a, **kw):
        out = real_base(*a, **kw)
        first.setdefault("reference", np.asarray(out[0], float))
        return out

    t0 = time.process_time()
    with mock.patch.object(m, "_multi_start_minimize", rec_ms), \
            mock.patch.object(o, "_compute_baseline_power", rec_base):
        o.optimize(inputs=solve_inputs(
            initial_state=s["state"], prices=s["prices"], outdoor_temps=s["outdoor"],
            wind_speeds=s["wind"], precipitation=s["rain"], solar_radiation=s["solar"],
            start_time=golden.START))
    first["solve_cpu"] = time.process_time() - t0
    first["prices"] = s["prices"]
    first["p_max"] = o.model.params.max_electrical_power
    return first


for name in only:
    f = record(CELLS[name])
    args = f["kw"]["args"]
    obj = f["objective"]
    lo, hi = (np.array(b, float) for b in zip(*f["bounds"]))
    ref = f["reference"][:len(lo)] if "reference" in f else None
    p = f["prices"][:len(lo)]
    prod = float(obj(f["x"], *args))
    seeds = {f"prod{i}": c for i, c in enumerate(f["candidates"])}
    if ref is not None:
        e = float(np.sum(np.minimum(ref, hi)) * DT)
        seeds["ref"] = np.clip(ref, lo, hi)
        for fr in (1.0, m._LOW_ENERGY_START_FRACTION, m._DEEP_LOW_ENERGY_START_FRACTION):
            seeds[f"refrank{fr}"] = np.clip(m._price_ranked_start(p, e * fr, f["p_max"], DT), lo, hi)
    gk = float(np.sum(f["candidates"][0]) * DT)
    seeds["guessdeep"] = np.clip(m._price_ranked_start(p, gk * m._DEEP_LOW_ENERGY_START_FRACTION, f["p_max"], DT), lo, hi)
    print(f"CELL {name} prod={prod:.6f} ncand={len(f['candidates'])} first_cpu={f['cpu']:.2f}s solve_cpu={f['solve_cpu']:.2f}s", flush=True)
    for k, c in seeds.items():
        t = time.process_time()
        r = REAL(obj, [c], f["bounds"], **f["kw"])
        v = float(obj(np.asarray(r.x, float), *args))
        print(f"  seed {k:14s} start={float(obj(c, *args)):12.4f} refined={v:.6f} d={v - prod:+.6f} cpu={time.process_time() - t:.2f}s", flush=True)
