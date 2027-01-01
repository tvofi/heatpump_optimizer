"""The prototypes, each a context manager over the tree as it is. Nothing here is production code."""
import contextlib
from dataclasses import replace
from unittest import mock

import numpy as np
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp, optimizer as O, runs, thermal_model as T

SHIP = dc.ship_charges
REACH = False
STEPS = [0]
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


_row_walk = charge_walk


def rows_walk(model, tank_c, dhw_kw, weather, draws, dt, level_kw):
    """One tank walk, at the first row's level; every row's charge at its own level on that tank. Row 0 is exact."""
    p, store, n = model.params, model.params.dhw_store, len(dhw_kw)
    hum = [None] * n if weather.humidity is None else weather.humidity
    level = np.atleast_2d(np.asarray(level_kw, float))
    temps, heats = np.empty((1, n + 1)), np.zeros((len(level), n))
    temps[0, 0] = t = float(tank_c)
    for i in range(n):
        if dhw_kw[i] > 0:
            heat = T.dhw_heat_kw(p, model.marginal_cop(float(weather.outdoor_temps[i]), "dhw", t, hum[i]), t, float(dhw_kw[i]), level[:, i])
            if p.pump_max_outlet_c is not None:
                heat = np.minimum(heat, max(p.pump_max_outlet_c - t, 0.0) * store.capacity_kwh_per_c / dt)
            heats[:, i] = heat
        t = temps[0, i + 1] = T.store_step(store, t, float(heats[0, i]), float(draws[i]), store.ambient_c, dt)[0]
    return temps, heats


@contextlib.contextmanager
def rows():
    with mock.patch(__name__ + ".charge_walk", rows_walk):
        with walk():
            yield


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
    off = ctx.off_or_held(forced_off)
    try:
        start = dc.startable_steps(out, planner._ctx_temps(ctx, *tank, out), start_below, charge_running)
        cand = None
        if REACH and np.any(need - got > dc.SHORTFALL_K):  # a need no plan serves whole: aim at what full power reaches
            most = np.full(ctx.n_steps, float(ctx.p_dhw_max)) if off is None else np.where(off, 0.0, ctx.p_dhw_max)
            reach = planner._ctx_temps(ctx, *tank, planner._ctx_clamp(ctx, tank[0], tank[1], np.asarray(limits[1], float), most))[1:]
            for share in (1.0, 0.5):
                aim = np.minimum(need, np.maximum(got, got + share * (reach - got) - 0.1))
                cand = dc._StoreProgram(planner, ctx, out, tank, (aim, np.maximum(limits[1], got)), off, space).plan(start.copy())
                if cand is not None:
                    break
        if cand is None:
            cand = dc._StoreProgram(planner, ctx, out, tank, (np.minimum(need, got), np.maximum(limits[1], got)), off, space).plan(start)
    finally:
        planner.charge_runs = None
    if cand is None:
        return out
    cand = take_back(planner, planner._ctx_clamp(ctx, tank[0], tank[1], np.asarray(limits[1], float), cand), store, limits, forced_off)
    miss = lambda x: float(np.maximum(need - planner._ctx_temps(ctx, *tank, x)[1:] - dc.SHORTFALL_K, 0.0).sum())
    if miss(cand) > miss(out) + 1e-6:
        return out
    return min((out, cand), key=lambda x: score(planner, ctx, tank, limits[0], x, space))


@contextlib.contextmanager
def prog():
    with mock.patch.object(dp, "ship_charges", _ship_prog):
        yield


@contextlib.contextmanager
def every():
    with walk(), prog():
        yield


@contextlib.contextmanager
def reach():
    global REACH
    REACH = True
    try:
        with walk(), prog():
            yield
    finally:
        REACH = False


@contextlib.contextmanager
def cut():
    """As ``reach`` with the least-run rounding stage gone: the clamp zeroes a trickle and the later stages buy the heat back."""
    with reach(), mock.patch.object(dp.DhwPlanner, "_apply_dhw_min_run", lambda self, **k: np.clip(k["plan"], 0.0, k["p_dhw_max"])):
        yield


def _lazy_min_run(self, plan, initial_temp, outdoor_temps, draw_rates, dt, p_dhw_max, min_run_power, max_temp, humidity=None):
    """The stage as it is, its reference refreshed only as far as the next test reads (#5437)."""
    plan = np.array(plan, float)
    weak = np.where((plan > 1e-6) & (plan < min_run_power))[0]
    if weak.size == 0:
        return np.clip(plan, 0.0, p_dhw_max)
    ceiling = np.asarray(max_temp, float); ceiling = np.concatenate([ceiling[:1], ceiling]) + 0.5
    power, n = min(min_run_power, p_dhw_max), plan.size
    base = self._dhw_plan_temps(plan, initial_temp, outdoor_temps, draw_rates, dt, humidity)
    joint = plan.copy(); joint[weak] = power
    temps = self._dhw_plan_temps(joint, initial_temp, outdoor_temps, draw_rates, dt, humidity)
    if np.all(temps <= np.maximum(ceiling[: temps.size], base) + 1e-9):
        return np.clip(joint, 0.0, p_dhw_max)
    valid = n

    def upto(end):
        nonlocal valid
        if end > valid:
            self._dhw_extend_temps(base, valid, plan[:end], outdoor_temps, draw_rates, dt, humidity); valid = end
    for slot in map(int, weak):
        upto(slot)
        trial, cand, pos, fits = plan.copy(), base.copy(), slot, True
        trial[slot] = power
        while pos < n:
            end = min(pos + dp._DHW_MIN_RUN_CHUNK, n)
            upto(end)
            self._dhw_extend_temps(cand, pos, trial[:end], outdoor_temps, draw_rates, dt, humidity)
            if not np.all(cand[pos + 1: end + 1] <= np.maximum(ceiling[pos + 1: end + 1], base[pos + 1: end + 1]) + 1e-9):
                fits = False; break
            pos = end
        if fits:
            plan, base, valid = trial, cand, n
        else:
            plan[slot] = 0.0; valid = min(valid, slot)
    return np.clip(plan, 0.0, p_dhw_max)


@contextlib.contextmanager
def lazy():
    with mock.patch.object(dp.DhwPlanner, "_apply_dhw_min_run", _lazy_min_run):
        yield


ROUNDS, TRIED, WITHIN = 24, [0], False


def settle(planner, plan, store, limits, forced_off, start_below, running):
    """One pass over whole steps: drop, move to a cheaper step, or add where short. Kept when the plan then misses no more
    in total, no step ends further under its need where nothing was short, every charge still runs and may start, and the
    energy plus the priced shortfall falls."""
    ctx, tank = store[0], store[1:]
    ceiling, off = np.asarray(limits[1], float), ctx.off_or_held(forced_off)
    need = np.minimum(np.asarray(limits[0], float), ceiling)
    charge, floor = planner.charge_runs, max(runs.floor_kw(planner.model.params.min_electrical_power), ctx.min_run_power)
    if floor > ctx.p_dhw_max:
        return plan
    temps_of = lambda x: planner._ctx_temps(ctx, *tank, x)

    def judged(y, t=None, x=None):
        """``y``'s walk, kelvin-steps short and score; from the first step where it leaves ``x``, whose walk is ``t``."""
        TRIED[0] += 1
        if x is None:
            t = temps_of(y)
        else:
            t, first = t.copy(), int(np.argmax(y != x))
            planner._dhw_extend_temps(t, first, y, ctx.outdoor_temps, tank[1], ctx.dt, ctx.humidity)
        x = y
        gap = np.maximum(need - t[1:] - dc.SHORTFALL_K, 0.0)
        return t, float(gap.sum()), float(np.sum(ctx.prices * x) * ctx.dt) + dp.hot_water_breach_cost(need, t, ctx.prices)

    x = np.array(plan, float)
    t, miss, cost = judged(x)
    top = np.maximum(ceiling, t[1:]) + 1e-6
    free = np.ones(ctx.n_steps, bool) if off is None else ~np.asarray(off, bool)
    # heat is added only for a need some plan can serve: what full power in every free step reaches
    owed = np.ones(ctx.n_steps, bool) if not WITHIN else need <= temps_of(np.where(free, ctx.p_dhw_max, 0.0))[1:] + dc.SHORTFALL_K
    whole = charge is not None and dc.charges_run(x, floor, not charge.clamped)

    def legal(y, ty):
        on = np.flatnonzero((y > 0) & (y != x))
        return np.all(ty[1:] <= top) and (not whole or dc.charges_run(y, floor, not charge.clamped)) and (
            not on.size or np.all(dc.startable_steps(y, ty, start_below, running)[on]))

    for _ in range(ROUNDS):
        best = None
        on = [int(i) for i in sorted(np.flatnonzero(x > 1e-6), key=lambda i: -ctx.prices[i] * x[i])]
        trials = []
        for i in on:
            y = x.copy(); y[i] = 0.0; trials.append(y)
        for i in on[:4]:  # the dearest charges, each to the cheapest free steps at its level
            for k in [int(k) for k in np.argsort(ctx.prices, kind="stable") if free[k] and x[k] <= 1e-6 and ctx.prices[k] < ctx.prices[i]][:8]:
                y = x.copy(); y[i], y[k] = 0.0, max(x[i], floor); trials.append(y)
        short = np.flatnonzero((need - t[1:] > dc.SHORTFALL_K) & owed)
        if short.size:
            reach = [int(k) for k in range(max(0, int(short[0]) - 16), int(short[-1]) + 1) if free[k] and x[k] < ctx.p_dhw_max - 1e-6]
            for k in reach:
                for level in (floor, ctx.p_dhw_max):
                    if level > x[k] + 1e-6:
                        y = x.copy(); y[k] = level; trials.append(y)
        for y in trials:
            ty, m, c = judged(y, t, x)
            if m <= miss + 1e-6 and c < cost - 1e-4 and legal(y, ty) and (best is None or c < best[3]):
                best = (y, ty, m, c)
        if best is None:
            break
        x, t, miss, cost = best
    return x


def _ship_settle(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=True):
    out = SHIP(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    return settle(planner, out, store, limits, forced_off, start_below, charge_running)


@contextlib.contextmanager
def settled():
    with walk(), mock.patch.object(dp, "ship_charges", _ship_settle):
        yield


@contextlib.contextmanager
def settled_cut():
    with settled(), mock.patch.object(dp.DhwPlanner, "_apply_dhw_min_run", lambda self, **k: np.clip(k["plan"], 0.0, k["p_dhw_max"])):
        yield


def _ship_settle_only(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=True):
    """The commit and the pass, without hold_to_the_hour: does the pass replace it?"""
    out = dc.commit_charges(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    out = out if store[0].top_kw is None else np.minimum(out, store[0].top_kw)
    return settle(planner, out, store, limits, forced_off, start_below, charge_running)


@contextlib.contextmanager
def settled_only():
    with walk(), mock.patch.object(dp, "ship_charges", _ship_settle_only):
        yield


@contextlib.contextmanager
def settled_only_cut():
    with settled_only(), mock.patch.object(dp.DhwPlanner, "_apply_dhw_min_run", lambda self, **k: np.clip(k["plan"], 0.0, k["p_dhw_max"])):
        yield


def _within(arm):
    @contextlib.contextmanager
    def run():
        global WITHIN
        WITHIN = True
        try:
            with arm():
                yield
        finally:
            WITHIN = False
    return run


@contextlib.contextmanager
def pass_only():
    with mock.patch.object(dp, "ship_charges", _ship_settle):
        yield


@contextlib.contextmanager
def rows_within():
    with mock.patch(__name__ + ".charge_walk", rows_walk), _within(settled)():
        yield


ARMS = dict(rows=rows, rowsw=rows_within, only_pass=_within(pass_only), hold_cut=_within(settled_cut), within=_within(settled), within_only=_within(settled_only), within_cut=_within(settled_only_cut), only=settled_only, only_cut=settled_only_cut, base=base, walk=walk, back=back, prog=prog, all=every, reach=reach, cut=cut, lazy=lazy, settle=settled, settle_cut=settled_cut)
