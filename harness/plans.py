"""Reviewer's own harness: plans of many random houses, digested to the last bit.

plans.py <tree> <out.pkl> <shard> <shards> <houses> [budget]      run with cwd = tree
Every house is drawn from the reviewer's seed alone, never from the tree. A pickle holds per house every array and number of
the result, and the reach: searches made, plans changed by hold_to_the_hour, tank steps walked.
"""
import os
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time, pickle, dataclasses, hashlib, json, traceback
from dataclasses import replace
from datetime import datetime
tree, out, shard, shards, total = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
budget = float(sys.argv[6]) if len(sys.argv) > 6 else None
sys.path[:0] = [f"{tree}/tests/hastub", f"{tree}/tests", f"{tree}/custom_components"]
import numpy as np
from heatpump_optimizer import dhw_charges as dc, defrost
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, ZoneGroupSpec
from profiles import solve_inputs

SEED = 730421
reach = {}
_hold, _search, _ext = dc.hold_to_the_hour, dc._hold_hour, ThermalModel.extend_dhw_temps


def hold(plan, *a, **k):
    reach["holds"] += 1
    reach["in"] = True
    got = _hold(plan, *a, **k)
    reach["in"] = False
    reach["moved"] += int(not np.array_equal(got, plan))
    reach["placed"] += int(np.sum((got > 0) & (plan <= 0)))
    return got


def search(*a, **k):
    reach["searches"] += 1
    return _search(*a, **k)


def ext(self, temps, start, plan, *a, **k):
    if reach.get("in"):
        reach["steps"] += len(plan) - start
    return _ext(self, temps, start, plan, *a, **k)


dc.hold_to_the_hour, dc._hold_hour, ThermalModel.extend_dhw_temps = hold, search, ext
if os.environ.get("NOCOUNT"):  # control: the search's own steps are not counted, in either tree
    from heatpump_optimizer import work
    _w = work.Work.walked
    work.Work.walked = lambda self, steps: None if reach.get("in") else _w(self, steps)


def house(i):
    r = np.random.default_rng([SEED, i])
    store = ("separate", "small", "large", "layered", "uniform", "tank_in_tank", "coil", "jacket")[i % 8]
    zones = 1 + (i // 8) % 3
    layout = {"layered": "single_tank_valve", "uniform": "single_tank_valve", "tank_in_tank": "valve_upper_direct_slab",
              "coil": "two_tank_4way"}.get(store, ("no_valve", "single_tank_valve", "slab_shunt")[int(r.integers(3))])
    cfg = {"dhw_enabled": True, "topology_layout": layout, "dhw_setpoint": float(r.choice([48, 50, 52, 55, 58])),
           "dhw_tank_volume": float({"small": 80, "large": 500}.get(store, r.choice([120, 180, 200, 300]))),
           "buffer_tank_volume": float(r.choice([50, 100, 300, 750])), "heat_loss_coefficient": float(r.uniform(0.06, 0.3))}
    if zones == 3 and layout in ("no_valve", "slab_shunt"):
        layout = cfg["topology_layout"] = "single_tank_valve"
    if layout != "no_valve":
        cfg["mixing_valve_mode"] = "manual"
    if store in ("layered", "uniform", "tank_in_tank"):
        cfg.update(combi_store=store, dhw_combi_tank_type="internal_coil")
    if store == "coil":
        cfg.update(wood_furnace_enabled=True, wood_tank_top_entity="sensor.w", dhw_wood_coil_enabled=True, two_zone_mode="on")
    if store == "jacket":
        cfg["dhw_exchanger"] = "jacket"
    if zones == 2:
        cfg["two_zone_mode"] = "on"
    if r.random() < 0.35:
        cfg["heat_pump_max_outlet_temp"] = float(r.choice([50, 55, 60]))
    if zones == 3 and store != "coil":
        import zone_rows
        cfg.update(two_zone_mode="on", zone_groups=[{**g, "emitter_share": 1.0} for g in zone_rows.groups(3)], buffer_tank_volume=750.0)
    p = ThermalParameters.from_config(cfg)
    p.max_electrical_power = float(r.choice([2.5, 4.0, 6.0, 9.0]))
    p.min_electrical_power = float(round(p.max_electrical_power * r.choice([0.15, 0.25, 0.4]), 3))
    p.dhw_daily_consumption = float(r.choice([60, 150, 300, 450]))
    p.dhw_cooling_rate = float(r.choice([0.1, 0.3, 0.8]))
    if r.random() < 0.35:
        p.cop_partload_derate = float(r.uniform(0.05, 0.3))  # heat beside the charge prices its level
    if r.random() < 0.2:
        p.charge_offset_dhw_k = float(r.uniform(1, 6))
    if zones == 3 and store != "coil":
        pass
    humid = r.random() < 0.6
    if humid:
        p.defrost_derate = defrost.DefrostDerate()
        if p.defrost_derate.factors:
            p.defrost_derate.factors = [[float(1 - 0.3 * r.random()) for _ in row] for row in p.defrost_derate.factors]
    minutes = float(r.choice([15, 30, 60]))
    hours = 12.0 if minutes == 15 else 24.0  # at most 48 steps
    n = int(hours * 60 / minutes)
    clock = np.arange(n) * minutes / 60
    shape = int(r.integers(4))
    prices = {0: r.uniform(0.3, 3.0, n), 1: np.where(clock < r.uniform(2, 9), 0.1, 6.0) + r.uniform(0, 0.05, n),
              2: 1.5 + np.sin(clock / 24 * 4 * np.pi + r.uniform(0, 6)) + r.normal(0, 0.1, n),
              3: np.where(r.random(n) < 0.3, r.uniform(-0.3, 0.3, n), r.uniform(1, 5, n))}[shape]
    mean = float(r.uniform(-15, 10))
    state = ThermalState(room_temperature=float(r.uniform(19.5, 22)), slab_temperature=float(r.uniform(21, 26)), dhw_temperature=float(r.uniform(36, cfg["dhw_setpoint"] + 2)),
                         buffer_tank_temperature=float(r.uniform(30, 48)), dhw_charge_under_way=bool(r.random() < 0.5),
                         dhw_start_hysteresis_k=None if r.random() < 0.5 else float(r.choice([2, 4, 7])),
                         wood_tank_temperature=float(r.uniform(35, 75)) if store == "coil" else None)
    kw = dict(initial_state=state, prices=prices, outdoor_temps=mean + 4 * np.sin((clock - 9) / 12 * np.pi), wind_speeds=r.uniform(0, 8, n),
              precipitation=np.zeros(n), solar_radiation=np.maximum(0, r.uniform(0, 400) * np.sin((clock - 6) / 12 * np.pi)),
              humidity=r.uniform(55, 100, n) if humid else None, start_time=datetime(2026, int(r.integers(1, 13)), 15, int(r.integers(24))))
    if r.random() < 0.3:
        kw["off_steps"] = r.random(n) < 0.12
    if r.random() < 0.25:
        kw["external_heat_kw"] = np.where(r.random(n) < 0.3, r.uniform(0.5, 4, n), 0.0)
    conf = OptimizationConfig(horizon_hours=hours, time_step_minutes=minutes, cycling_cost=float(r.choice([0, 0.3])),
                              peak_price_per_kw=float(r.choice([0, 0, 40])))
    return dict(store=store, zones=zones, layout=layout, humid=humid, minutes=minutes, shape=shape, one_store=p.one_store, coil=p.dhw_coil_active,
                outlet=p.pump_max_outlet_c is not None, partload=p.cop_partload_derate > 0, off="off_steps" in kw, ext="external_heat_kw" in kw,
                groups=len(p.zone_groups), dhw=p.dhw_enabled, two=p.two_zone_enabled), p, conf, kw


def flat(v):
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        v = {f.name: getattr(v, f.name) for f in dataclasses.fields(v)}
    if isinstance(v, np.ndarray):
        return (v.dtype.str, v.shape, v.tobytes())
    if isinstance(v, dict):
        return {str(k): flat(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [flat(x) for x in v]
    return repr(v)


rows = {}
FIRST = int(os.environ.get('FIRST', 0))
for i in range(FIRST + shard, total, shards):
    reach.clear(); reach.update(holds=0, moved=0, placed=0, searches=0, steps=0, **{"in": False})
    t0 = time.process_time()
    try:
        tag, p, conf, kw = house(i)
        inp = solve_inputs(**kw)
        if budget:
            inp = replace(inp, limits=replace(inp.limits, work_budget=budget))
        opt = HeatPumpOptimizer(ThermalModel(p), conf)
        res = opt.optimize(inputs=inp)
        got = {f.name: flat(getattr(res, f.name)) for f in dataclasses.fields(res) if f.name != "solve_time_ms"}
        got["ledger"] = repr([(k, v) for k, v in sorted(vars(opt.model if hasattr(opt, "model") else opt._model if hasattr(opt, "_model") else opt).items()) if k.startswith("_step_")])
        rows[i] = dict(tag=tag, got=got, dhw=float(np.sum(res.dhw_power_schedule)), reach=dict(reach), cpu=time.process_time() - t0)
    except Exception as e:
        rows[i] = dict(tag=None, error=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-900:])
pickle.dump(rows, open(out, "wb"))
print("houses", len(rows), "errors", sum("error" in r for r in rows.values()))
