"""mb_store_bounds -- D2 M1 identity "no store crosses a physical bound", every golden scenario.

Metric: per scenario, the number of (store, step) samples outside the store's physical bound
(tolerance 1e-9 K), over (a) the recorded fixture tests/golden/<name>.json, (b) the fresh
published plan trajectory (HeatPumpOptimizer.optimize via golden.capture), and (c) an
operating-point sweep: the plan's own trajectory walk (ThermalModel.simulate_trajectory_with_dhw /
simulate_trajectory, identified bit-equal to the result) replayed at schedules {plan, all-zero,
all-p_max (space and DHW)} x outdoor shifts {0, -20 K, +15 K}. Also prints each store's margin
to each bound (min over steps of value-lower and upper-value), K.
Count key: temperatures the production walk returns (thermal_model.ThermalModel.simulate_step /
store_step), and the result's published trajectories.

Bounds (each from the model's own equations, thermal_model.py at the baseline):
  every store: finite (no NaN/inf).
  LOWER (no store has a cooling source; every heat input is >= 0 -- pump heat cop*P>=0,
    external heat max(0,.), solar>=0, internal gains asserted >=0 -- and every loss pulls toward
    outdoor or a tank room; the Euler step is kept monotone by _substeps_and_loss):
    room/upper/lower/slab >= min(initial zone/slab temps, min outdoor over the horizon) ;
    buffer >= min(initial buffer, buffer_room_temp, min outdoor, min over steps of the coldest
      zone it feeds) [_valve_two_zone_delivery floor_temp = min(T_upper, T_slab); standing loss to
      buffer_room_temp] ;
    dhw >= min(initial dhw, dhw inlet reference, tank_room_temp) [store_step floor] ;
    wood >= min(initial wood, inlet, tank_room_temp, coldest zone) [apply_dhw_coil floor = inlet;
      wood_share/avail_wood floor = coldest zone; standing loss to tank_room_temp].
  UPPER (no store hotter than the hottest source that can feed it):
    dhw <= max(initial, DhwStore.rating_max_temp = dhw_hard_max_temp, combi: min with
      buffer_max_temp) [store_step rating clamp] ;
    buffer (valved) <= max(initial, buffer_max_temp) [_simulate_step_* dT_cap];
    buffer (unvalved) <= initial (pass-through with standing loss only) ;
    wood <= max(initial, const.WOOD_TANK_MAX_TEMP = 95) ;
    zone stores (room/upper/lower/slab), valved: <= max(initial zone temps, max buffer/wood over
      the trajectory) [emitter_delivery: t_mix <= supply] ;
    zone stores, unvalved: <= max(initial, configured heating-flow ceiling
      thermal_model.configured_flow_heat_c(cfg), default const.DEFAULT_FLOW_HEAT_C = 55 C) --
      the pump cannot warm an emitter or slab above the supply temperature it can produce.

Command (repo root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/mb_store_bounds.py [scenario ...]
   --perturb : in-memory perturbation self-test: thermal_model.store_step's rating clamp is
               disabled (DhwStore.rating_max_temp read as +inf via a wrapped store_step), so a
               charged tank must cross its rating in the max-power sweep and the count must rise.
Expected: RESULT store_bounds_violations_plan_total=0 (recorded + fresh plans), sweep counts printed
per scenario; with --perturb the sweep count rises.
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: 4-core linux sandbox, Python 3.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import dataclasses  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402

import mb_common as c  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import mixing_valve  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

TOL = 1e-9
ZONES = ("room", "upper", "lower", "slab")


def bounds_for(p, cfg, state0, traj, outdoor):
    """dict store -> (lo, hi) arrays/scalars for the trajectory ``traj``."""
    valved = (p.mixing_valve_mode or mixing_valve.MODE_NONE) in mixing_valve.THROTTLING_MODES
    zone_init = [state0.room_temperature, state0.slab_temperature]
    if p.two_zone_enabled:
        zone_init += [state0.upper_floor_temperature, state0.lower_floor_temperature]
    out_min = float(np.min(outdoor))
    zone_lo = min(min(zone_init), out_min)
    inlet = float(p.dhw_inlet_reference)
    coldest = np.minimum(np.asarray(traj.get("upper", traj["room"]), float), np.asarray(traj["slab"], float))
    if not p.two_zone_enabled:
        coldest = np.minimum(np.asarray(traj["room"], float), np.asarray(traj["slab"], float))
    # the floor at step i+1 may sit at the coldest zone of step i
    coldest_run = np.minimum.accumulate(coldest)
    b = {}
    flow_ceiling = float(tm.configured_flow_heat_c(cfg))
    if valved:
        src = [np.max(traj["buffer"])]
        if "wood" in traj:
            src.append(np.max(traj["wood"]))
        zone_hi = max(max(zone_init), *[float(s) for s in src])
    else:
        zone_hi = max(max(zone_init), flow_ceiling)
    for z in ZONES:
        if z in traj:
            b[z] = (zone_lo, zone_hi)
    if "buffer" in traj:
        lo = np.minimum(min(state0.buffer_tank_temperature, float(p.buffer_room_temp), out_min), coldest_run)
        hi = max(state0.buffer_tank_temperature, float(p.buffer_max_temp)) if valved else state0.buffer_tank_temperature
        b["buffer"] = (lo, hi)
    if "dhw" in traj and p.dhw_enabled:
        store = p.dhw_store
        lo = min(state0.dhw_temperature, inlet, float(store.ambient_c), float(p.tank_room_temp))
        if store.combi:
            lo = min(lo, float(np.min(b.get("buffer", (lo, 0))[0])))
        hi = max(state0.dhw_temperature, float(store.rating_max_temp))
        b["dhw"] = (lo, hi)
    if "wood" in traj and state0.wood_tank_temperature is not None:
        lo = np.minimum(min(state0.wood_tank_temperature, inlet, float(p.tank_room_temp), out_min), coldest_run)
        hi = max(state0.wood_tank_temperature, float(const.WOOD_TANK_MAX_TEMP))
        b["wood"] = (lo, hi)
    return b


def count(traj, bnds):
    viol = 0
    margins = {}
    nonfinite = 0
    first = None
    for store, (lo, hi) in bnds.items():
        v = np.asarray(traj[store], float)
        nf = int(np.sum(~np.isfinite(v)))
        nonfinite += nf
        lo_a = np.broadcast_to(np.asarray(lo, float), v.shape)
        hi_a = np.broadcast_to(np.asarray(hi, float), v.shape)
        dl, dh = v - lo_a, hi_a - v
        bad = (dl < -TOL) | (dh < -TOL) | ~np.isfinite(v)
        k = int(np.sum(bad))
        viol += k
        if k and first is None:
            i = int(np.argmax(bad))
            first = (store, i, float(v[i]), float(lo_a[i]), float(hi_a[i]))
        margins[store] = (float(np.min(dl)), float(np.min(dh)))
    return viol, nonfinite, margins, first


def fixture_traj(name):
    path = golden.GOLDEN_DIR / f"{name}.json"
    d = json.loads(path.read_text())
    d = d.get("payload", d)
    m = {"room": "room_temp_trajectory", "slab": "slab_temp_trajectory", "upper": "upper_temp_trajectory",
         "lower": "lower_temp_trajectory", "buffer": "buffer_temp_trajectory", "dhw": "dhw_temp_trajectory",
         "wood": "wood_temp_trajectory"}
    return {k: np.asarray(d[v], float) for k, v in m.items() if d.get(v)}, np.asarray(d["outdoor_temps"], float)


def result_traj(res):
    m = {"room": "room_temp_trajectory", "slab": "slab_temp_trajectory", "upper": "upper_temp_trajectory",
         "lower": "lower_temp_trajectory", "buffer": "buffer_temp_trajectory", "dhw": "dhw_temp_trajectory",
         "wood": "wood_temp_trajectory"}
    out = {}
    for k, v in m.items():
        a = getattr(res, v, None)
        if a is not None and len(a):
            out[k] = np.asarray(a, float)
    return out


def config_of(name):
    spec = golden.SCENARIOS[name]
    cfg = golden.house(two_zone=spec.get("two_zone", False), dhw=spec.get("dhw", True))
    cfg.update(spec.get("config_overrides") or {})
    return cfg


def run(name):
    s = c.solve(name)
    walk, res, st0 = s["walk"], s["result"], s["state0"]
    p = walk["model"].params
    gains = [float(p.internal_gains)] + ([float(x) for x in p.internal_gains_profile]
                                         if p.internal_gains_profile is not None else [])
    assert min(gains) >= 0.0, f"{name}: negative internal gain {min(gains)}"
    cfg = config_of(name)
    outdoor = np.asarray(walk["kwargs"]["weather"].outdoor_temps, float)
    rows = {}
    ft, fo = fixture_traj(name)
    rows["recorded"] = count(ft, bounds_for(p, cfg, st0, ft, fo))
    rt = result_traj(res)
    rows["fresh"] = count(rt, bounds_for(p, cfg, st0, rt, outdoor))
    space0, dhw0 = c.walk_inputs(walk)
    n = len(space0)
    p_max = float(p.max_electrical_power)
    sweep_v = sweep_nf = 0
    sweep_first = None
    worst_margin = {}
    for sname, sp, dh in (("plan", space0, dhw0), ("zero", np.zeros(n), None if dhw0 is None else np.zeros(n)),
                          ("max", np.full(n, p_max), None if dhw0 is None else np.full(n, p_max))):
        for shift in (0.0, -20.0, 15.0):
            w = walk["kwargs"]["weather"]
            w2 = dataclasses.replace(w, outdoor_temps=np.asarray(w.outdoor_temps, float) + shift)
            wk = dict(walk)
            wk["kwargs"] = dict(walk["kwargs"], weather=w2)
            tr = c.replay(wk, space=sp, dhw=dh)
            v, nf, mg, first = count(tr, bounds_for(p, cfg, st0, tr, w2.outdoor_temps))
            sweep_v += v
            sweep_nf += nf
            if v and sweep_first is None:
                sweep_first = (sname, shift, first)
            for k, (a, b_) in mg.items():
                o = worst_margin.get(k, (np.inf, np.inf))
                worst_margin[k] = (min(o[0], a), min(o[1], b_))
    return rows, (sweep_v, sweep_nf, sweep_first, worst_margin)


_ORIG_STORE_STEP = tm.store_step


def _no_rating_store_step(store, temp, heat_in_kw, draw_nominal_kw, ambient_temp, dt_hours):
    return _ORIG_STORE_STEP(dataclasses.replace(store, rating_max_temp=float("inf")), temp,
                            heat_in_kw, draw_nominal_kw, ambient_temp, dt_hours)


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(golden.SCENARIOS)
    if "--perturb" in sys.argv:
        tm.store_step = _no_rating_store_step
    plan_total = sweep_total = 0
    try:
        for name in names:
            rows, (sv, snf, sfirst, wm) = run(name)
            rv, rnf, rmg, rfirst = rows["recorded"]
            fv, fnf, fmg, ffirst = rows["fresh"]
            plan_total += rv + fv
            sweep_total += sv
            mg = " ".join(f"{k}:lo{a:+.3f}/hi{b:+.3f}" for k, (a, b) in sorted(fmg.items()))
            wmg = " ".join(f"{k}:lo{a:+.3f}/hi{b:+.3f}" for k, (a, b) in sorted(wm.items()))
            print(f"RESULT store_bounds_violations[{name}] recorded={rv} fresh={fv} nonfinite={rnf + fnf} "
                  f"sweep={sv} sweep_nonfinite={snf} | plan_margins_K {mg} | sweep_margins_K {wmg} "
                  f"| first_plan={rfirst or ffirst} first_sweep={sfirst}", flush=True)
    finally:
        tm.store_step = _ORIG_STORE_STEP
    print(f"RESULT store_bounds_violations_plan_total={plan_total}")
    print(f"RESULT store_bounds_violations_sweep_total={sweep_total}")
    c.tail()


if __name__ == "__main__":
    main()
