"""One plan of a house from disinfection_guarded_houses.json, and the walk of the tree's thermal model that gives it.

    imported by disinfection_guarded.py, after disinfection_cycle.enter(tree) has put a tree's code and test profiles on the path

``solve`` runs the tree's optimizer once; ``delivered`` holds the first steps of a plan to what one pump can give; ``the_walk`` is the
model and arguments the plan was published with, so that a caller can live the plan with one input changed.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import dataclasses
from datetime import datetime

import numpy as np

from heatpump_optimizer import optimizer as O, thermal_model as TM
from profiles import prices as price_day, solve_inputs, weather

START = datetime(2026, 1, 15)
#: The walk's temperatures by position; the second tuple is the thermal state's field for each name a walk or a plan carries.
KEYS = ("room", "slab", "upper", "lower", "dhw")
ENDS = {"room": "room_temperature", "slab": "slab_temperature", "upper": "upper_floor_temperature", "lower": "lower_floor_temperature",
        "buffer": "buffer_tank_temperature", "wood": "wood_tank_temperature", "dhw": "dhw_temperature"}

#: The walks made since the last solve began: the published plan's is found among them by its temperatures.
WALKS = []
SCORED = []


def _noted(name, fields):
    real = getattr(TM.ThermalModel, name)

    def walk(self, *a, **k):
        out = real(self, *a, **k)
        WALKS.append((name, self, {**dict(zip(fields, a)), **{n: v for n, v in k.items() if n != "end_state"}}, out))
        del WALKS[:-4000]
        return out
    setattr(TM.ThermalModel, name, walk)


_noted("simulate_trajectory", ("initial_state", "power_schedule", "weather"))
_noted("simulate_trajectory_with_dhw", ("initial_state", "space_power_schedule", "dhw_power_schedule", "weather"))
_objectives = O.HeatPumpOptimizer._solve_objectives


def _scored(self, h):
    SCORED[:] = [h]
    return _objectives(self, h)


O.HeatPumpOptimizer._solve_objectives = _scored


def problem(w):
    """The model's parameters, the optimizer's config, the state and the series of one house."""
    if "out" in w:  # a day of one temperature
        params = TM.ThermalParameters.from_config(w["config"])
        at = float(w["start"])
        state = TM.ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=at, buffer_tank_temperature=at,
                                outdoor_temperature=float(w["out"]), dhw_hours_since_legionella=160.0)
        assert w["price"] == "night" and params.cop_flow_carnot, "a combi store without the valve's pump law is no real house"
        px = np.where(np.arange(96) < 32, 0.4, 2.2)
        return params, O.OptimizationConfig(), state, px, np.full(96, float(w["out"])), np.zeros(96), np.zeros(96), np.zeros(96)
    c = w["config"]
    params = TM.ThermalParameters.from_config(c)
    cfg = dataclasses.replace(O.OptimizationConfig.from_mapping(c), horizon_hours=24, time_step_minutes=15)
    ot, wi, ra, so = (np.asarray(x, dtype=float)[:96] for x in weather(w["climate"], START))
    combi = bool(getattr(params, "combi_tank_active", False))
    state = TM.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]), dhw_temperature=50.0,
                            dhw_hours_since_legionella=w["add"]["hours"], upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                            buffer_tank_temperature=50.0 if combi else 40.0, wood_tank_temperature=45.0 if params.wood_tank_configured else None)
    px = np.asarray(price_day(w["price"], START), dtype=float)[:96]
    return params, cfg, state, px, ot, wi, ra, so


def _published(r, hot):
    """The walk the plan was published with: every published temperature must be the walk's, or None."""
    tank = bool(len(hot))
    told = {0: r.room_temp_trajectory, 1: r.slab_temp_trajectory, 2: r.upper_temp_trajectory, 3: r.lower_temp_trajectory, 6: r.wood_temp_trajectory,
            **({4: r.dhw_temp_trajectory} if tank else {}), (5 if tank else 4): r.buffer_temp_trajectory}
    told = {i: np.asarray(v, dtype=float) for i, v in told.items() if v is not None and len(v)}
    if not ({0, 4} if tank else {0}) <= set(told):
        return None
    for name, model, call, out in reversed(WALKS):
        if (name == "simulate_trajectory_with_dhw") != tank or (tank and not np.allclose(call["dhw_power_schedule"], hot, atol=1e-9, rtol=0)):
            continue
        if max(float("inf") if out[i] is None or len(out[i]) != len(v) else float(np.max(np.abs(np.asarray(out[i], dtype=float) - v))) for i, v in told.items()) < 1e-4:
            return name, model, call
    return None


def solve(params, cfg, state, px, ot, wi, ra, so, start):
    """One plan: its draws, temperatures and reasons, and the limits it was asked to keep."""
    o = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg)
    WALKS.clear()
    r = o.optimize(inputs=solve_inputs(initial_state=state, prices=px, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=start))
    n = len(px)
    two = bool(params.two_zone_enabled)
    shown = _published(r, r.dhw_power_schedule or ())
    heat = None if shown is None else shown[2].get("space_power_schedule", shown[2].get("power_schedule"))
    keep = lambda x: [round(float(v), 7) for v in x] if x is not None and len(x) else []
    floor = np.asarray(SCORED[0].temp_min_bounds, dtype=float)  # the product's own minimum in each step
    if floor.shape != (n,):
        raise ValueError(f"one minimum per step wanted, got {floor.shape}")
    target_s = np.asarray(SCORED[0].comfort_targets, dtype=float)
    ceil_s = np.asarray(SCORED[0].temp_max_bounds, dtype=float)
    return {"status": str(r.status)[:60], "reasons": list(r.dhw_reasons or ["idle"]), "pump": float(params.max_electrical_power),
            "combi": bool(getattr(params, "combi_tank_active", False)), "space": keep(r.power_schedule),
            "hot": keep(r.dhw_power_schedule) if len(r.dhw_power_schedule or ()) else [0.0] * n, "heat": keep(heat), "floor": keep(floor), "target": keep(target_s), "ceil": keep(ceil_s), "max": cfg.max_temp,
            "need": keep(o._dhw_requirement), "room": keep(r.room_temp_trajectory), "upper": keep(r.upper_temp_trajectory) if two else [],
            "lower": keep(r.lower_temp_trajectory) if two else [], "slab": keep(r.slab_temp_trajectory), "buffer": keep(r.buffer_temp_trajectory),
            "wood": keep(r.wood_temp_trajectory), "dhw": keep(r.dhw_temp_trajectory)}


def _within(space, hot, heat, top):
    """What one pump of ``top`` kW gives of a plan: hot water first in a step booked as hot water, else the room first.
    Returns both draws, the room's heat in proportion, and whether anything was planned over the maximum."""
    space, hot, heat = (np.asarray(x, dtype=float) for x in (space, hot, heat))
    over = np.maximum(space + hot - top, 0.0)
    if float(over.max(initial=0.0)) < 1e-6:
        return space, hot, heat, False
    booked = hot > TM.MIN_RUNNING_DRAW_KW
    water = np.where(booked, np.minimum(hot, top), np.minimum(hot, np.maximum(top - space, 0.0)))
    room = np.where(over > 0, np.minimum(space, top - water), space)
    return room, water, heat * np.where(space > 0, room / np.where(space > 0, space, 1.0), 1.0), True


def delivered(d, steps):
    """The first ``steps`` of a plan as the pump can live them; the walk is one of the last solve's that begins as the plan does."""
    d = dict(d)
    if not _within(d["space"][:steps], d["hot"][:steps], d["space"][:steps], d["pump"])[3]:
        return d
    names = lambda tank: ("room", "slab", "upper", "lower", *(("dhw", "buffer", "wood") if tank else ("buffer", "-", "wood")))
    for name, model, call, out in sorted(reversed(WALKS), key=lambda x: x[0] != "simulate_trajectory_with_dhw"):  # the walks that hold the hot water first
        tank = name == "simulate_trajectory_with_dhw"
        at = dict(zip(names(tank), out))
        if not all(np.allclose(np.asarray(at[k], dtype=float)[:steps + 1], d[k][:steps + 1], atol=1e-5, rtol=0) for k in ENDS if d[k] and at.get(k) is not None):
            continue
        if tank and not np.allclose(np.asarray(call["dhw_power_schedule"], dtype=float)[:steps], d["hot"][:steps], atol=1e-5, rtol=0):
            continue
        key = "space_power_schedule" if tank else "power_schedule"
        heat = np.array(call[key], dtype=float)
        room, water, heat[:steps], _ = _within(d["space"][:steps], d["hot"][:steps], heat[:steps], d["pump"])
        if not tank and not np.array_equal(water, np.asarray(d["hot"][:steps], dtype=float)):  # this walk cannot give less hot water
            continue
        now = {**call, key: heat}
        if tank:
            hot = np.array(call["dhw_power_schedule"], dtype=float)
            hot[:steps] = water
            now["dhw_power_schedule"] = hot
        at = dict(zip(names(tank), getattr(model, name)(**now)))
        d["space"], d["hot"] = [*map(float, room), *d["space"][steps:]], [*map(float, water), *d["hot"][steps:]]
        if d["heat"]:
            d["heat"] = [*map(float, heat[:steps]), *d["heat"][steps:]]
        for k in ENDS:
            if d[k] and at.get(k) is not None:
                d[k] = [round(float(v), 7) for v in at[k]]
        if d["combi"]:  # one store: the tap's temperature is the store's, whichever walk gave it
            d["dhw"] = list(d["buffer"])
        return d
    raise LookupError("a plan over the pump's maximum whose walk is not found")


def the_walk(d):
    """The walk that gives the plan's own first half hour; a combi walk starts its hot water a little off the store's, so the start is not compared."""
    best = 9e9
    for name, model, call, got in reversed(WALKS):
        if name == "simulate_trajectory_with_dhw" and got[4] is not None:
            miss = max(abs(float(got[i][j]) - d[k][j]) for i, k in enumerate(KEYS) if d.get(k) and got[i] is not None for j in (1, 2))
            best = min(best, miss)
            if miss < 1e-5:
                return model, call
    raise LookupError(f"nearest walk is {best:.4g} off")
