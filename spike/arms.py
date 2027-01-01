"""The prototypes, each a context manager over the tree as it is. Nothing here is production code."""
import contextlib
from dataclasses import replace
from unittest import mock

import numpy as np
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp, optimizer as O, runs, thermal_model as T

SHIP = dc.ship_charges
_SOLVE = {}


@contextlib.contextmanager
def base():
    yield


def charge_walk(model, tank_c, dhw_kw, weather, draws, dt, level_kw):
    """One tank walk: (tank after each step, heat of each step's charge), the charge bounded by taper and outlet.

    ``level_kw`` may hold one row per schedule; the tank then has a row each."""
    p, store = model.params, model.params.dhw_store
    n = len(dhw_kw)
    hum = [None] * n if weather.humidity is None else weather.humidity
    level = np.atleast_2d(np.asarray(level_kw, float))
    temps, heats = np.empty((len(level), n + 1)), np.zeros((len(level), n))
    for r in range(len(level)):
        t = temps[r, 0] = float(tank_c)
        for i in range(n):
            heat = 0.0
            if dhw_kw[i] > 0:
                heat = T.dhw_charge_kw(model, t, float(dhw_kw[i]), float(weather.outdoor_temps[i]), hum[i], float(level[r, i]))
                heat = T.outlet_bounded_kw(p, store, heat, t, dt)
            heats[r, i] = heat
            t = temps[r, i + 1] = T.store_step(store, t, heat, float(draws[i]), store.ambient_c, dt)[0]
    return temps, heats


def _with_dhw(weather, dhw_power_kw, model, space_power_kw=None):
    if dhw_power_kw is None:
        return weather
    p, below = model.params, None
    if p.dhw_charge_below:
        dhw = np.asarray(dhw_power_kw, float)
        derated = space_power_kw is not None and not weather.dhw_alone and p.cop_partload_derate
        level = np.asarray(space_power_kw, float) + dhw if derated else dhw
        tank, hours, dt = _SOLVE["now"]
        draws = np.array([model.dhw_draw_rate(float(h)) for h in hours[: len(dhw)]])
        heats = charge_walk(model, tank, dhw, weather, draws, dt, level)[1]
        below = T.charge_below_kw(p, heats if np.ndim(level) == 2 else heats[0])
    return replace(weather, dhw_power_kw=dhw_power_kw, store_below_kw=below)


@contextlib.contextmanager
def walk():
    with mock.patch.object(O, "_with_dhw_power", _with_dhw):
        yield


def take_back(planner, plan, store, limits, forced_off):
    """Drops a charge step, dearest first, where no step ends further under its need and every charge left still runs."""
    ctx, tank = store[0], store[1:]
    need = np.minimum(np.asarray(limits[0], float), np.asarray(limits[1], float))
    charge, floor = planner.charge_runs, runs.floor_kw(planner.model.params.min_electrical_power)

    def short(x):
        return np.maximum(need - planner._ctx_temps(ctx, *tank, x)[1:], dc.SHORTFALL_K)
    x = np.array(plan, float)
    if charge is not None and not dc.charges_run(x, floor, not charge.clamped):
        charge = None
    allowed = short(x)
    for i in sorted(np.flatnonzero(x > 1e-6), key=lambda i: -ctx.prices[i]):
        y = x.copy(); y[i] = 0.0
        if (charge is None or dc.charges_run(y, floor, not charge.clamped)) and np.all(short(y) <= allowed + 1e-9):
            x = y
    return x


def _ship_back(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=True):
    out = SHIP(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    return take_back(planner, out, store, limits, forced_off)


@contextlib.contextmanager
def back():
    with mock.patch.object(dp, "ship_charges", _ship_back):
        yield


def score(planner, ctx, tank, need, x, space):
    """Energy at the planning prices plus the priced shortfall: the one yardstick for every candidate."""
    temps = planner._ctx_temps(ctx, *tank, x)
    return float(np.sum(ctx.prices * x) * ctx.dt) + dp.hot_water_breach_cost(need, temps, ctx.prices)


def _ship_prog(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=True):
    """Candidates by score: the chain's plan taken back, and the store program's with no start price."""
    out = _ship_back(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    ctx, tank = store[0], store[1:]
    floor = runs.floor_kw(planner.model.params.min_electrical_power)
    if ctx.p_dhw_max < floor or not np.any(out > 0) or planner.charge_runs is not None:
        return out
    space = np.zeros(ctx.n_steps) if space_demand is None else np.clip(space_demand, 0, None)
    need = np.minimum(np.asarray(limits[0], float), np.asarray(limits[1], float))
    got = planner._ctx_temps(ctx, *tank, out)[1:]
    planner.charge_runs = dc.ChargeRuns(0.0, charge_running, False)
    try:
        prog = dc._StoreProgram(planner, ctx, out, tank, (np.minimum(need, got + 0.0), np.maximum(limits[1], got)),
                                ctx.off_or_held(forced_off), space)
        cand = prog.plan(dc.startable_steps(out, planner._ctx_temps(ctx, *tank, out), start_below, charge_running))
    finally:
        planner.charge_runs = None
    if cand is None:
        return out
    cand = take_back(planner, planner._ctx_clamp(ctx, tank[0], tank[1], np.asarray(limits[1], float), cand), store, limits, forced_off)
    return min((out, cand), key=lambda x: score(planner, ctx, tank, limits[0], x, space))


@contextlib.contextmanager
def prog():
    with mock.patch.object(dp, "ship_charges", _ship_prog):
        yield


@contextlib.contextmanager
def every():
    with walk(), prog():
        yield


ARMS = dict(base=base, walk=walk, back=back, prog=prog, all=every)
