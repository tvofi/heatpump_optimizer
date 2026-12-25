#!/usr/bin/env python3
"""Ablation arms over named solve rows. One process per (row, arm), one TSV line per solve."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse
import inspect
import multiprocessing as mp
import sys
import time
import traceback
from datetime import datetime

COLUMNS = ["row", "arm", "seed", "objective_value", "predicted_cost(space+dhw)", "dhw_heating_cost", "peak_cost",
           "baseline_cost", "saving(predicted_savings)", "dhw_breach_cost", "dhw_short_worst_K", "dhw_short_Kh",
           "dhw_under_tapmin_worst_K", "room_margin_K", "floor_zone_margin_K", "max_dhw_tank_C", "max_buffer_C",
           "opt_evaluations", "msm_evals", "batch_rows", "scalar_walks", "status", "wall_s", "hits"]

# name -> (kind, price profile or "sine", weather profile or constant degC, extra spec)
COMBI = {
    "c_typ_0C_max55": ("x", "winter_typical", 0.0, {"dhw_setpoint": 55.0}),
    "c_extreme_cold_max60": ("x", "winter_extreme", "winter_cold", {"dhw_setpoint": 60.0}),
    "c_narrow_mild_max50": ("x", "winter_narrow", "winter_mild", {"dhw_setpoint": 50.0}),
    "c_shoulder_max55": ("x", "shoulder", "shoulder", {"dhw_setpoint": 55.0}),
    "c_flat_mild_max50": ("x", "flat", "winter_mild", {"dhw_setpoint": 50.0}),
    "c_sine_0C_504l": ("x", "sine", 0.0, {}),
    "c_typ_mild_nobuffer_max60": ("x", "winter_typical", "winter_mild", {"dhw_setpoint": 60.0, "buffer_tank_volume": 0.0}),
    "c_typ_0C_cycledue_max55": ("x", "winter_typical", 0.0, {
        "dhw_setpoint": 55.0, "dhw_legionella_enabled": True, "dhw_combi_legionella_force": True, "_since_leg": 1000.0}),
    "c_typ_0C_cycledue_6kw": ("x", "winter_typical", 0.0, {
        "dhw_setpoint": 55.0, "dhw_legionella_enabled": True, "dhw_combi_legionella_force": True, "_since_leg": 1000.0,
        "max_electrical_power": 6.0}),
    "c_typ_m15_max40_smallrad": ("x", "winter_typical", -15.0, {
        "dhw_setpoint": 40.0, "dhw_min_temp": 34.0, "max_electrical_power": 6.0, "slab_heat_transfer": 0.25}),
    "c_typ_0C_max55_6kw": ("x", "winter_typical", 0.0, {"dhw_setpoint": 55.0, "max_electrical_power": 6.0}),
}
ROWS = {
    "combi": {k: ("combi",) + v[1:] for k, v in COMBI.items()},
    "separate": {"s" + k[1:]: ("separate",) + COMBI[k][1:] for k in ("c_typ_0C_max55", "c_shoulder_max55", "c_sine_0C_504l")},
    "twofloor": {
        "t_typ_cold": ("house", "winter_typical", "winter_cold", {"two_zone": True}),
        "t_extreme_cold_valve750": ("house", "winter_extreme", "winter_cold", {
            "two_zone": True, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}),
        "t_flat_mild": ("house", "flat", "winter_mild", {"two_zone": True}),
        "t_typ_cold_smalltank": ("house", "winter_typical", "winter_cold", {
            "two_zone": True, "buffer_tank_volume": 30.0, "mixing_valve_mode": "manual"}),
        "t_shoulder": ("house", "shoulder", "shoulder", {"two_zone": True}),
        "t_narrow_mild_valve750": ("house", "winter_narrow", "winter_mild", {
            "two_zone": True, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}),
        "t_typ_cold_captariff": ("house", "winter_typical", "winter_cold", {
            "two_zone": True, "_cfg": {"peak_price_per_kw": 25.0, "peak_threshold_kw": 2.0}}),
    },
    "groups": {
        "g2_direct_typ_cold": ("house", "winter_typical", "winter_cold", {"_groups": "pair"}),
        "g2_slab_flat_mild": ("house", "flat", "winter_mild", {"_groups": "slabpair"}),
        "g3_narrow_mild_valve500": ("house", "winter_narrow", "winter_mild", {
            "_groups": "three", "buffer_tank_volume": 500.0, "mixing_valve_mode": "smart_read"}),
        "g4_shoulder": ("house", "shoulder", "shoulder", {"_groups": "four"}),
    },
    "onezone": {
        "o_typ_cold": ("house", "winter_typical", "winter_cold", {}),
        "o_shoulder": ("house", "shoulder", "shoulder", {}),
    },
}
ALL = {n: spec for rows in ROWS.values() for n, spec in rows.items()}
ARMS = ["ship", "jitter", "no_held_at_limit", "no_unrefused", "no_quieten", "no_work_limit", "combi_repair_as_tank",
        "no_serving", "exchange4", "no_group_continuation", "no_corner_rounding", "no_bracket", "no_lanes",
        "level_reference", "no_start_anchor", "no_cycle_room", "no_tap_need", "no_space_stop", "space_stop_no_flow",
        "planted", "tank_repair_best", "groups_use_corner", "floors_use_group", "work_limit_1p5", "exchange20", "tank_cap_cop", "small_tank_span"]

HITS = {}
COUNT = {"msm_evals": 0, "batch_rows": 0, "scalar_walks": 0}


def counted(label, fn):
    HITS.setdefault(label, 0)

    def run(*a, **k):
        HITS[label] += 1
        return fn(*a, **k)
    return run


def modules():
    return [m for n, m in list(sys.modules.items()) if m is not None and n.split(".")[0] == "heatpump_optimizer"]


def patch_all(owner, name, new, label=None):
    """Replace ``owner.name`` (and every product-module alias of the same object); count calls."""
    label = label or name
    if name not in vars(owner):
        raise RuntimeError(f"patch {label}: {owner.__name__} has no {name}")
    old = vars(owner)[name]
    if isinstance(owner, type):
        wrapped = property(counted(label, new.fget)) if isinstance(old, property) else counted(label, new)
        setattr(owner, name, wrapped)
        return
    wrapped, done = counted(label, new), 0
    for mod in modules():
        for attr, val in list(vars(mod).items()):
            if val is old:
                setattr(mod, attr, wrapped)
                done += 1
    if not done:
        raise RuntimeError(f"patch {label}: matched nothing")


def set_const(mod, name, value, via_mod, via_name):
    """Set a constant; ``hits`` counts calls of the function that reads it."""
    if name not in vars(mod):
        raise RuntimeError(f"no constant {name}")
    setattr(mod, name, value)
    patch_all(via_mod, via_name, vars(via_mod)[via_name], f"{via_name}(reads {name})")


def apply_arm(arm, price_mean):
    import numpy as np
    import heatpump_optimizer.optimizer as om
    import heatpump_optimizer.dhw_charges as dc
    import heatpump_optimizer.thermal_model as tm
    import heatpump_optimizer.tariff as tf
    import heatpump_optimizer.lockstep as ls
    TP, HPO = tm.ThermalParameters, om.HeatPumpOptimizer
    if arm in ("ship", "jitter"):
        return
    if arm == "no_held_at_limit":
        patch_all(om, "_held_at_limit", lambda opt, h, draw_rates, space, dhw: dhw)
    elif arm == "no_unrefused":
        patch_all(om, "_unrefused", lambda opt, h, space, heat, dhw, flux: (space.copy(), np.zeros(len(space), dtype=bool)))
    elif arm == "no_quieten":
        # descend_quietened then keeps the ordinary descent's end; repair_caps grants no quiet-only round
        patch_all(dc, "off_after_charges", lambda space, charges, lows=0.0: None)
    elif arm == "no_work_limit":
        set_const(dc, "CAP_REPAIR_WORK", 1e9, dc, "repair_caps")
        patch_all(dc, "cap_round", dc.cap_round)  # rounds run: 0 means the limit was never at stake
    elif arm == "combi_repair_as_tank":
        src = inspect.getsource(dc.repair_caps)
        for old, new in (("result, evaluations(), result.full_steps is not None", "result, evaluations(), False"),
                         ("served = result.unpriced_space is not None", "served = False")):
            assert src.count(old) == 1, old
            src = src.replace(old, new)
        ns = {}
        exec(compile("from __future__ import annotations\n" + src, "repair_caps_as_tank", "exec"), dc.__dict__, ns)
        patch_all(dc, "repair_caps", ns["repair_caps"])
        patch_all(dc, "cap_round", dc.cap_round)
    elif arm == "no_serving":
        patch_all(om, "_served_arm", lambda opt, through, entry, shipped, served=False: shipped)
        patch_all(om, "_store_short", lambda requirement, temps, prices: None)
    elif arm == "exchange4":
        set_const(om, "_COMBI_EXCHANGE_ROUNDS", 4, om, "_combi_flux_exchange")
    elif arm == "no_group_continuation":
        patch_all(om, "_with_group_continuation", lambda opt, first, pair, bounds, cands, maxiter, args=(): cands)
    elif arm == "no_corner_rounding":
        patch_all(om, "_with_continuation", lambda opt, pair, bounds, cands, maxiter: cands)
    elif arm == "no_bracket":
        patch_all(tf, "_checked_bracket", lambda first, k, scale, lo, hi, surplus: (
            np.full(scale.size, -np.inf), np.full(scale.size, np.inf)))
    elif arm == "no_lanes":
        def in_order(works):
            out = []
            for work in works:
                try:
                    out.append(work(lambda batch: batch))
                except Exception as err:  # noqa: BLE001
                    out.append(err)
            return out
        patch_all(ls, "run_together", in_order)
    elif arm == "groups_use_corner":  # one continuation rule: the two floors' for groups too
        cont = om._with_continuation
        patch_all(om, "_with_group_continuation", lambda opt, first, pair, bounds, cands, maxiter, args=(): cont(
            opt, tuple((lambda f: (lambda *a, **k: f(*a, *args, **k)))(f) for f in pair) if args else pair, bounds, cands, maxiter))
    elif arm == "floors_use_group":  # one continuation rule: the groups' for two floors too
        group = om._with_group_continuation
        patch_all(om, "_with_continuation", lambda opt, pair, bounds, cands, maxiter: group(opt, 0, pair, bounds, cands, maxiter))
    elif arm == "tank_cap_cop":  # the deficit at the cap's COP, as before the span was integrated
        import heatpump_optimizer.heat_price as hp
        patch_all(hp, "tank_refill_per_cop", lambda cop_at, cap_c, kwh_per_k: (lambda deficit: deficit / cop_at(cap_c)))
    elif arm == "small_tank_span":  # a tank too small to plan around priced by the one rule
        import textwrap
        src = textwrap.dedent(inspect.getsource(HPO._deferred_energy_cost))
        old = 'if store == "buffer" and not p.buffer_is_store:'
        assert src.count(old) == 1
        ns = {}
        exec(compile("from __future__ import annotations\n" + src.replace(old, "if False:"), "small_tank", "exec"), om.__dict__, ns)
        patch_all(HPO, "_deferred_energy_cost", ns["_deferred_energy_cost"])
    elif arm == "work_limit_1p5":
        set_const(dc, "CAP_REPAIR_WORK", 1.5, dc, "repair_caps")
    elif arm == "exchange20":
        set_const(om, "_COMBI_EXCHANGE_ROUNDS", 20, om, "_combi_flux_exchange")
    elif arm == "tank_repair_best":  # one repair rule: the best round ships for a separate tank as well
        src = inspect.getsource(dc.repair_caps)
        old = "evaluations(), result.full_steps is not None"
        assert src.count(old) == 1
        ns = {}
        exec(compile("from __future__ import annotations\n" + src.replace(old, "evaluations(), True"), "repair_best", "exec"), dc.__dict__, ns)
        patch_all(dc, "repair_caps", ns["repair_caps"])
    elif arm == "level_reference":
        level = om._level_held_state
        patch_all(om, "_thermostat_held_state", lambda model, state, weather, target, dt=0.25: level(model, state, weather, target))
    elif arm == "no_start_anchor":
        patch_all(HPO, "_start_anchor", lambda self, baseline_power, weather, initial_state, dt, comfort_targets: baseline_power)
    elif arm == "no_cycle_room":
        real = tm.combi_dhw_net_kw

        def step_net(model, store, step, temp, dhw_power_kw, draw_nominal_kw, outdoor_temp, humidity, dt_hours, level_kw):
            return real(model, store, temp, dhw_power_kw, draw_nominal_kw, outdoor_temp, humidity, dt_hours=dt_hours, level_kw=level_kw)

        def net(*a, space_kw=0.0, **k):
            return real(*a, space_kw=space_kw if space_kw == -np.inf else 0.0, **k)
        patch_all(tm, "_combi_step_net_kw", step_net)
        patch_all(tm, "combi_dhw_net_kw", net)
    elif arm == "no_tap_need":
        patch_all(TP, "dhw_everyday_max_c", property(lambda self: self.dhw_max_temp))
    elif arm == "no_space_stop":
        patch_all(TP, "pump_heat_stop_c", lambda self, flow_c: self.pump_max_outlet_c)
        patch_all(TP, "buffer_store_max_c", property(lambda self: self.buffer_charge_max_c))
    elif arm == "space_stop_no_flow":
        def stop_c(self, flow_c):
            if not (self.dhw_combi_tank_enabled and self.combi_tank_active):
                return self.pump_max_outlet_c
            stop = self.dhw_everyday_max_c
            return min(stop, self.pump_max_outlet_c or stop)
        patch_all(TP, "pump_heat_stop_c", stop_c)
    elif arm == "planted":
        real_msm = om._multi_start_minimize

        def planted(objective, candidates, bounds, args=(), maxiter=300, batch_objective=None,
                    move_starts=lambda candidates, maxiter: candidates, free_batch=None):
            HITS.setdefault("planted_branch", 0)
            if price_mean > 0.1:
                HITS["planted_branch"] += 1
                inner = move_starts
                move_starts = lambda c, m: list(inner(c, m))[::-1]  # only equal scores change order
            return real_msm(objective, candidates, bounds, args, maxiter, batch_objective, move_starts, free_batch)
        patch_all(om, "_multi_start_minimize", planted)
    else:
        raise ValueError(f"unknown arm {arm}")


def group_specs(kind):
    from heatpump_optimizer.zone_groups import ZoneGroupSpec, serialize_zone_groups
    slab = {"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.4}
    temps = {"pair": (21.0, 19.0), "slabpair": (21.0, 19.0), "three": (21.0, 20.0, 17.0), "four": (21.0, 22.0, 19.0, 15.0)}[kind]
    names = "abcd"[: len(temps)]
    specs = []
    for i, (g, day) in enumerate(zip(names, temps)):
        emit = slab if kind == "slabpair" or (kind == "four" and i == 0) else {}
        specs.append(ZoneGroupSpec(
            g, g, thermal_mass_kwh_per_k=3.0, adjacency=((names[(i + 1) % len(names)], 0.2),),
            comfort_day_c=day, comfort_night_c=day, comfort_min_c=day - 2.0, **emit))
    return serialize_zone_groups(specs)


def build(spec, jitter, seed=12345):
    """(optimizer, inputs, price mean) for one row, on the tree's own builders."""
    import dataclasses
    import numpy as np
    import heatpump_optimizer.optimizer as om
    from profiles import house, prices as price_profile, weather as weather_profile, solve_inputs
    kind, price, wx, extra = spec
    extra = dict(extra)
    start = datetime(2026, 4, 15) if price == "shoulder" else datetime(2026, 1, 15)
    since = extra.pop("_since_leg", None)
    cfg_over = extra.pop("_cfg", None)
    n = 96
    if isinstance(wx, float):
        out, wind, rain, sun = np.full(n, wx), None, None, None
    else:
        out, wind, rain, sun = weather_profile(wx, start)
    p = 0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n) if price == "sine" else price_profile(price, start)
    if jitter:
        p = p * (1.0 + jitter * np.random.default_rng(seed).choice([-1.0, 1.0], size=p.size))
    state_kw = dict(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]))
    if kind in ("combi", "separate"):
        # r11_d0_combi_dhw_breach_price.py's _MOD and _COMBI plant
        plant = {"min_electrical_power": 0.53, "max_electrical_power": 3.0, "dhw_enabled": True, "dhw_tank_volume": 200.0,
                 "buffer_tank_volume": 504.0, "mixing_valve_mode": "smart_write", "valve_write_configured": True,
                 "combi_dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0,
                 "dhw_combi_tank_enabled": kind == "combi", **extra}
        params = om.ThermalParameters(**plant)
        if plant["buffer_tank_volume"] > 0:
            assert params.combi_tank_active == (kind == "combi")
        config = om.OptimizationConfig(clamp_planned_levels=True)
        if since is not None:
            state_kw["dhw_hours_since_legionella"] = since
    else:
        two = extra.pop("two_zone", False)
        groups = extra.pop("_groups", None)
        stored = house(two_zone=two, dhw=False, **extra)
        if groups:
            stored["zone_groups"] = group_specs(groups)
        params = om.ThermalParameters.from_config(stored)
        params.dhw_enabled = False
        config = om.OptimizationConfig.from_mapping(stored)
        if cfg_over:
            config = dataclasses.replace(config, **cfg_over)
        if two or groups:
            state_kw.update(upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=35.0)
    opt = om.HeatPumpOptimizer(om.ThermalModel(params), config)
    inputs = solve_inputs(initial_state=om.ThermalState(**state_kw), prices=p, outdoor_temps=out, wind_speeds=wind,
                          precipitation=rain, solar_radiation=sun, start_time=start)
    return opt, inputs, float(np.mean(p))


def measure(opt, inputs):
    import numpy as np
    import heatpump_optimizer.optimizer as om
    Model = om.ThermalModel
    real_batch, real_walk, real_dhw = Model.simulate_trajectory_batch, Model.simulate_trajectory, Model.simulate_trajectory_with_dhw

    def batch(self, *a, **k):
        first = a[0] if a else next(v for v in k.values() if np.ndim(v) == 2)
        COUNT["batch_rows"] += len(np.atleast_2d(first))
        return real_batch(self, *a, **k)

    def walk(self, *a, **k):
        COUNT["scalar_walks"] += 1
        return real_walk(self, *a, **k)

    def walk_dhw(self, *a, **k):
        COUNT["scalar_walks"] += 1
        return real_dhw(self, *a, **k)
    Model.simulate_trajectory_batch, Model.simulate_trajectory, Model.simulate_trajectory_with_dhw = batch, walk, walk_dhw
    floors, real_bounds = [], opt._build_comfort_bounds

    def bounds(*a, **k):
        got = real_bounds(*a, **k)
        floors.append(np.array(got[1], dtype=float))
        return got
    opt._build_comfort_bounds = bounds
    real_msm = om._multi_start_minimize

    def msm(*a, **k):
        got = real_msm(*a, **k)
        COUNT["msm_evals"] += int(got.evaluations)
        return got
    om._multi_start_minimize = msm
    res = opt.optimize(inputs=inputs)
    p = opt.model.params
    two = bool(p.two_zone_enabled)
    room, floor = om._judged(res, two, floors[-1])

    def margin(t, f):
        t, f = np.asarray(t, dtype=float), np.asarray(f, dtype=float)
        if t.shape[-1] == f.shape[-1] + 1:
            t = t[..., 1:]
        return float(np.min(t - f))
    zone_margin = None
    if np.ndim(floors[-1]) > 1:
        zone_margin = margin(np.array(list(res.zone_temps.values())), floors[-1])
    elif two:
        zone_margin = margin(np.array([res.upper_temp_trajectory, res.lower_temp_trajectory]), floors[-1])
    tank = np.asarray(res.dhw_temp_trajectory or [], dtype=float)
    short = kh = tap = None
    if tank.size and opt._dhw_requirement is not None:
        gaps = np.maximum(om.hot_water_gaps(opt._dhw_requirement, tank), 0.0)
        short, kh = float(np.max(gaps)), float(np.sum(gaps) * opt.config.dt_hours)
        req = np.asarray(opt._dhw_requirement, dtype=float)
        at_tap = req >= p.dhw_min_temp - 1e-6  # steps whose requirement is at or over the tap minimum
        under = np.maximum(p.dhw_min_temp - tank[1:][: req.size], 0.0)[at_tap[: tank.size - 1]]
        tap = float(np.max(under)) if under.size else 0.0
    buf = np.asarray(res.buffer_temp_trajectory or [], dtype=float)
    status = str(res.status)
    return [res.objective_value, res.predicted_cost, res.dhw_heating_cost, res.peak_cost, res.baseline_cost,
            res.predicted_savings, res.dhw_breach_cost, short, kh, tap, margin(room, floor), zone_margin,
            float(tank[1:].max()) if tank.size else None, float(buf[1:].max()) if buf.size else None,
            opt._evaluations, COUNT["msm_evals"], COUNT["batch_rows"], COUNT["scalar_walks"], status.replace("\t", " ").replace("\n", " ")]


def fmt(v):
    if v is None:
        return "-"
    return f"{v:.9g}" if isinstance(v, float) else str(v)


def one(job):
    tree, row, arm, jitter, seed = job
    t0 = time.monotonic()
    try:
        tree = os.path.abspath(tree)
        sys.path[:0] = [os.path.join(tree, d) for d in ("tests/hastub", "custom_components", "tests")] + [tree]
        import heatpump_optimizer.optimizer as om
        assert om.__file__.startswith(tree), om.__file__
        opt, inputs, mean = build(ALL[row], jitter if seed or arm == "jitter" else 0.0, seed or 12345)
        apply_arm(arm, mean)
        t0 = time.monotonic()
        values = measure(opt, inputs)
        wall = time.monotonic() - t0
        hits = ";".join(f"{k}={v}" for k, v in HITS.items()) or "-"
        return True, "\t".join([row, arm, str(seed), *map(fmt, values), f"{wall:.1f}", hits])
    except Exception as err:  # noqa: BLE001
        tail = traceback.format_exc().strip().splitlines()[-4:]
        return False, "\t".join([row, arm, str(seed), "ERROR", f"{type(err).__name__}: {err}", " | ".join(tail)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--rows", required=True, help="set names or row names, comma separated: " + ",".join(ROWS))
    ap.add_argument("--arms", required=True, help=",".join(ARMS))
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--jitter", type=float, default=1e-6)
    ap.add_argument("--seeds", default="0", help="0: the row's own prices; another seed jitters every price by --jitter, for every arm alike")
    a = ap.parse_args()
    rows = []
    for name in a.rows.split(","):
        if name in ROWS:
            rows += list(ROWS[name])
        elif name in ALL:
            rows.append(name)
        else:
            ap.error(f"unknown row or set {name}")
    arms = a.arms.split(",")
    bad = [x for x in arms if x not in ARMS]
    if bad:
        ap.error(f"unknown arm {bad}")
    jobs = [(a.tree, r, m, a.jitter, int(s)) for r in rows for s in a.seeds.split(",") for m in arms]
    print("\t".join(COLUMNS), flush=True)
    ok = 0
    with mp.get_context("spawn").Pool(a.jobs, maxtasksperchild=1) as pool:
        for good, line in pool.imap_unordered(one, jobs, chunksize=1):
            ok += good
            print(line, flush=True)
    print(f"EXAMINED {ok} of {len(jobs)}", flush=True)


if __name__ == "__main__":
    main()
