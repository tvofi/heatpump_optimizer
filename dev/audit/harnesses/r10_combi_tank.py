"""R10-COMBI-TANK-STORE (#3225): one store for space heating and hot water.

    PYTHONPATH=tests/hastub:custom_components:tests \\
        python3 dev/audit/harnesses/r10_combi_tank.py [ARM ...]

Synthetic installs only; no private data. The install is the issue's shape:
a 504 l store behind a smart-write valve with a 40 l potable coil and the
manual's 111 W standing loss at 65 degC (UA 111/45 W/K), eps 0.85 unless an
arm says otherwise. Every arm prints ``RESULT name=value`` lines;
no arm asserts, tests/features.py's R10-COMBI-TANK-STORE block does that,
except ``refused``, which exits 1 when its control reads dead.

``issue``: the battery's components and stored kWh at 55 degC for the
workaround base offers (a 504 l "DHW tank" beside the 504 l buffer, both on
one probe) against the combi store: the workaround counts the water twice.

``off_identity``: the store view with the option off, field for field
against the separate tank's own properties (1 when bitwise equal).

``balance`` / ``ua_zero`` / ``eps_null``: ``store_step`` over a 48-step day.
It gives the kWh residual of ``C * dT`` against its booked terms; the same with UA 0.
It also gives the end temperatures at eps 0.6 and 1.0 of a store cooling from 64.5 degC
with the tap kept above 40 degC (a 65 degC setpoint keeps the rating above it).

``legionella_eps``: the cycle's (due, step, hour) at eps 0.6 and 1.0.

``lp_flux``: kWh the DHW planner buys with no space flux and with a 2 kW
valve draw over the four hours before a 19-21 window, combi and separate.

``exchange``: a joint solve at a two-tier price day. It gives the rounds the flux
exchange took, the worst shortfall below the hot-water requirement, and the
same solve with zero exchange rounds (the null). It adds the solve's seconds,
the published ``dhw_heating_cost`` and the tap's draw on the same day. The
rounds are the hot-water builds of any planner but the one handed in: the
rounds build on a planner of their own, the handed one only commits. The
same four figures again on the separate tank (``separate_*``). Per row it gives
the recount's (R11-SEAM-combi-split): the space heat the settled series
draws from the store, the result's ``combi_dhw_fraction``, the fraction the
shipped plan's own flux would give, the recounted hot-water kWh. Last is the
bitwise ``repr`` of ``dhw_heating_cost``, ``predicted_savings`` and
``predicted_cost`` the null controls compare across trees.

``refused`` (R11-DHW-CANDIDATE-STAGE carry 20, the settle of outside pull
request 3529, Bankaifan's). It runs on ``r11_honest_dhw_runs.py combi``'s three
solves (a start priced, cannot duty-cycle, and unengaged), each at the
exchange's rounds and at zero rounds (the null). It gives the kWh the store refuses
at its rating, from the buffer node's ledger (``_step_buffer_refused``, the
node a combi store is) over a replay of the solver's last
``simulate_trajectory_with_dhw`` call on the published pair. Beside it the
combined steps under the floor by ``r11_honest_dhw_runs.low()`` (floor 1.0
kW, the running rule ``MIN_RUNNING_DRAW_KW``, slack 1e-9). It gives how many carry hot
water, and each counted step's index, levels and shortfall, so a solver
tolerance residue at the floor does not read as double heating. Control:
the same replay with hot water at ``max_electrical_power`` on every step,
which must refuse heat; exits 1 when a control refuses none or no call
matches the published pair.

``split_attrs``: the four hot-water readers a user sees (DHW Heating Cost,
DHW Energy and DHW Cost sensors, the climate's ``dhw_heating_cost``) and one
space reader. On the issue's store with combi on and off: 1 where the reader
publishes ``dhw_split`` (Carry 10; Home Assistant's default of None stands in
for a class with no attributes).

``equiv``: the two comparison mutants the mutation ledger triages as
equivalent, each the operator's own text compiled over the head's function
(``dhw_store_of``'s ``eps >=`` to ``>``, ``store_step``'s ``d_temp >`` to
``>=`` and ``new_temp <`` to ``<=``). Each is run against the head over a grid holding
each comparison's tie. It gives the
cases that differ, the ties the grid reaches, and a tie-only control that
moves only the tied result (it must differ on every tie, or the grid does not
reach one).
"""
from __future__ import annotations

import inspect
import math
import sys
import time
from dataclasses import replace
from datetime import datetime

import numpy as np

from heatpump_optimizer import battery, heat_energy, mixing_valve
from heatpump_optimizer import optimizer as optmod
from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.dhw_planner import DhwPlanner
from heatpump_optimizer.dhw_schedule import parse_windows
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, _Horizon
from profiles import solve_inputs


#: The MFS 600 S's ErP standing loss, 111 W at 65 degC (carry 4, item 1), as
#: the cooling rate its UA of 111/45 W/K gives at 25 K over 544 l.
RATE = 0.111 / 45.0 * 25.0 / (tm.WATER_SPECIFIC_HEAT * 544.0)


def params(combi=True, eps=0.85, **kw):
    base = dict(buffer_tank_volume=504.0, mixing_valve_mode=mixing_valve.MODE_SMART_WRITE,
                dhw_enabled=True, dhw_tank_volume=200.0, combi_potable_volume_l=40.0,
                buffer_cooling_rate=RATE)
    base.update(kw)
    return tm.ThermalParameters(dhw_combi_tank_enabled=combi, combi_dhw_effectiveness=eps, **base)


def state(t=50.0, since=1.0):
    return tm.ThermalState(room_temperature=21.0, slab_temperature=23.0,
                           buffer_tank_temperature=t, dhw_temperature=t,
                           outdoor_temperature=0.0, dhw_hours_since_legionella=since)


def horizon(st, n=96, dt=0.25):
    return _Horizon(
        initial_state=st, prices=np.full(n, 1.0), outdoor_temps=np.full(n, 0.0),
        wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n),
        start_time=None, n_steps=n, dt=dt, comfort_targets=np.full(n, 21.0),
        temp_min_bounds=np.full(n, 17.0), temp_max_bounds=np.full(n, 23.0),
        step_hours=np.arange(n) * dt, solar_gains=np.zeros(n), heat_loss_factors=np.ones(n),
        forecast={}, t_start=0.0)


def opt_for(p):
    return HeatPumpOptimizer(tm.ThermalModel(p), OptimizationConfig(
        horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0))


def planner(p):
    o = opt_for(p)
    return DhwPlanner(o.model, o.config, o._pv_surplus, o._price_known)


def arm_issue():
    for label, p in (("workaround", params(combi=False, dhw_tank_volume=504.0)),
                     ("combi", params())):
        b = battery.build(p, state(55.0), comfort_min=20.0, comfort_max=23.0,
                          dhw_min=45.0, dhw_max=60.0, cop=3.0)
        tanks = [c for c in b.components if c.name in ("buffer_tank", "dhw_tank")]
        print(f"RESULT {label}_tank_components={len(tanks)}")
        print(f"RESULT {label}_tank_kwh_per_c={sum(c.capacity_kwh_per_c for c in tanks):.4f}")
    print(f"RESULT combi_store_ua_w_per_k={params().dhw_store.ua_kw_per_c * 1000.0:.4f}")


def arm_off_identity():
    p = params(combi=False)
    s = p.dhw_store
    same = (s.capacity_kwh_per_c == p.dhw_tank_thermal_mass
            and s.ua_kw_per_c == p.dhw_tank_heat_loss_coefficient
            and s.charge_max_temp == p.dhw_max_temp and s.rating_max_temp == p.dhw_hard_max_temp
            and s.inlet_c == p.dhw_inlet_reference and not s.combi)
    print(f"RESULT off_store_bitwise={int(same)}")


def walk(store, t0, heat, draw, dt=0.5):
    temps, terms = [t0], []
    for q_in, q_draw in zip(heat, draw):
        t = temps[-1]
        new, refused, injected, debited = tm.store_step(store, t, q_in, q_draw, 20.0, dt)
        terms.append((q_in - debited - store.ua_kw_per_c * (t - 20.0) - refused + injected) * dt)
        temps.append(new)
    return temps, terms


def arm_balance(ua_zero=False):
    store = params().dhw_store
    if ua_zero:
        store = replace(store, ua_kw_per_c=0.0)
    heat = [3.0 * math.sin(i / 5.0) - 1.0 for i in range(48)]
    draw = [0.0 if i % 7 else 6.0 for i in range(48)]
    temps, terms = walk(store, 58.0, heat, draw)
    gap = store.capacity_kwh_per_c * (temps[-1] - temps[0]) - math.fsum(terms)
    print(f"RESULT {'ua_zero' if ua_zero else 'balance'}_residual_kwh={gap:.3e}")


def arm_eps_null():
    for eps in (0.6, 1.0):
        temps, _ = walk(params(eps=eps, dhw_setpoint=65.0).dhw_store, 64.5, [1.6] * 6, [2.0] * 6)
        print(f"RESULT eps_{eps}_end_c={temps[-1]:.12f}")


def arm_legionella_eps():
    for eps in (0.6, 1.0):
        p = params(eps=eps, dhw_legionella_enabled=True, dhw_legionella_temp=60.0,
                   dhw_legionella_interval_days=7.0, dhw_daily_consumption=0.0,
                   dhw_min_temp=30.0, dhw_schedule_enabled=True,
                   dhw_windows=parse_windows("18:00-19:00"))
        plan, _ = planner(p)._build_dhw_requirements(
            horizon(state(50.0, since=7 * 24.0 - 6.0)), p_max=4.0)
        print(f"RESULT legionella_eps_{eps}=({plan.legionella_due},{plan.legionella_step},"
              f"{plan.legionella_hour})")


def arm_lp_flux():
    exo = np.zeros(96)
    exo[60:76] = -2.0
    for combi in (True, False):
        for label, series in (("none", np.zeros(96)), ("draw", exo)):
            p = params(combi=combi, dhw_schedule_enabled=True,
                       dhw_windows=parse_windows("19:00-21:00"), dhw_min_temp=40.0)
            plan, _ = planner(p)._build_dhw_requirements(
                horizon(state(50.0)), p_max=4.0, tank_exo_kw=series)
            kind = "combi" if combi else "separate"
            print(f"RESULT lp_flux_{kind}_{label}_kwh={float(np.sum(plan.schedule)) * 0.25:.4f}")


def _shipped_flux(opt, h, space, shipped, prior, draws):
    """The space side's net flux under the shipped hot-water plan itself: the
    exchange's ``net_under`` closure, rebuilt from its module-level parts."""
    exo = optmod._combi_dhw_exo(opt.model, h, shipped, draws, prior)
    temps = opt.model.simulate_trajectory(
        initial_state=h.initial_state, power_schedule=space,
        weather=optmod._with_buffer_exo(optmod.WeatherSeries.from_horizon(h), exo), dt_hours=h.dt,
        valve_targets=h.valve_targets, step_hours=h.step_hours)[4]
    return optmod.combi_space_net_kw(opt.model.params.dhw_store, temps, exo, h.dt)


def arm_exchange():
    prices = np.full(96, 1.5)
    prices[:20] = 0.8
    prices[64:80] = 4.0
    rounds_taken = []
    real = optmod._combi_flux_exchange
    fraction_of = getattr(heat_energy, "combi_dhw_fraction", None)
    seen = {}

    def counted(opt, h, planner_, space, dhw, draws, p_max):
        # The rounds build on a planner of their own, not the one handed in
        # (the commit build's), so the count is of builds by any other planner.
        calls = {"n": 0}
        build = DhwPlanner._build_dhw_requirements

        def wrapped(self, *a, **k):
            calls["n"] += self is not planner_
            seen["settled"] = k.get("tank_exo_kw")
            return build(self, *a, **k)

        DhwPlanner._build_dhw_requirements = wrapped
        try:
            shipped = real(opt, h, planner_, space, dhw, draws, p_max)
            if seen.get("settled") is not None:
                seen["shipped"] = _shipped_flux(opt, h, space, shipped, seen["settled"], draws)
                seen["draws"], seen["dt"] = draws, h.dt
            return shipped
        finally:
            DhwPlanner._build_dhw_requirements = build
            rounds_taken.append(calls["n"])

    rows = (("exchange", True, None), ("null", True, 0),
            ("separate_exchange", False, None), ("separate_null", False, 0))
    for label, combi, rounds in rows:
        o = opt_for(params(combi=combi))
        saved = optmod._COMBI_EXCHANGE_ROUNDS
        optmod._combi_flux_exchange = counted
        seen.clear()
        rounds_taken.clear()
        if rounds is not None:
            optmod._COMBI_EXCHANGE_ROUNDS = rounds
        try:
            t0 = time.perf_counter()
            r = o.optimize(inputs=solve_inputs(
                initial_state=state(50.0), prices=prices, outdoor_temps=np.full(96, 0.0),
                wind_speeds=np.zeros(96), precipitation=np.zeros(96),
                solar_radiation=np.zeros(96), start_time=datetime(2026, 1, 15)))
            secs = time.perf_counter() - t0
        finally:
            optmod._combi_flux_exchange = real
            optmod._COMBI_EXCHANGE_ROUNDS = saved
        req = np.asarray(o._dhw_requirement)
        gap = float(np.max(req - np.asarray(r.dhw_temp_trajectory)[1:req.size + 1]))
        dhw_kwh = float(np.sum(r.dhw_power_schedule)) * 0.25
        print(f"RESULT {label}_rounds={rounds_taken[-1] if rounds_taken else 0}")
        print(f"RESULT {label}_worst_shortfall_c={gap:.3f}")
        print(f"RESULT {label}_dhw_kwh={dhw_kwh:.3f}")
        # What the user sees for the same day: the published DHW Heating Cost
        # (next 24 h), and the tap's own draw the store serves (kWh_th).
        print(f"RESULT {label}_published_dhw_heating_cost={r.dhw_heating_cost:.3f}")
        draws = o.model.dhw_draw_rates(np.arange(96) * 0.25 % 24.0)
        print(f"RESULT {label}_tap_draw_kwh_th={float(np.sum(draws)) * 0.25:.3f}")
        print(f"RESULT {label}_solve_s={secs:.2f}")
        # The recount (R11-SEAM-combi-split): the space heat the settled
        # series draws from the store, the fraction the result carries. Also the
        # fraction the shipped plan's own flux would give, and the bitwise
        # figures the null controls compare (repr, so a last-bit move shows).
        settled = seen.get("settled")
        drawn = None if settled is None else float(np.sum(np.maximum(-np.asarray(settled), 0.0))) * 0.25
        fraction = getattr(r, "combi_dhw_fraction", None)
        shipped = (None if fraction_of is None or "shipped" not in seen
                   else fraction_of(seen["draws"], seen["shipped"], seen["dt"]))
        print(f"RESULT {label}_space_drawn_kwh_th={'none' if drawn is None else f'{drawn:.3f}'}")
        print(f"RESULT {label}_fraction={fraction!r}")
        print(f"RESULT {label}_fraction_shipped_flux={shipped!r}")
        print(f"RESULT {label}_dhw_kwh_recounted={dhw_kwh * (1.0 if fraction is None else fraction):.3f}")
        print(f"RESULT {label}_dhw_heating_cost_repr={r.dhw_heating_cost!r}")
        print(f"RESULT {label}_predicted_savings={r.predicted_savings!r}")
        print(f"RESULT {label}_predicted_cost={r.predicted_cost!r}")


def _refused_kwh(model, kw: dict, dhw=None) -> float:
    """kWh the combi store refuses at its rating over one replayed
    ``simulate_trajectory_with_dhw`` call: the buffer node's ledger
    (``_step_buffer_refused``, kW) times dt, summed over the steps. (The
    combi store is the buffer node, so ``store_step``'s refused term is not
    the one it books). ``kw`` is the call's bound arguments; ``dhw``
    replaces its hot-water schedule."""
    kw = dict(kw, **({} if dhw is None else {"dhw_power_schedule": dhw}))
    dt, seen, step = kw.get("dt_hours", 0.25), [], tm.ThermalModel.simulate_step

    def booked(self, *a, **k):
        out = step(self, *a, **k)
        seen.append(self._step_buffer_refused)
        return out

    tm.ThermalModel.simulate_step = booked
    try:
        model.simulate_trajectory_with_dhw(**kw)
    finally:
        tm.ThermalModel.simulate_step = step
    return float(np.sum(seen)) * dt


def arm_refused():
    """Carry 20 (R11-DHW-CANDIDATE-STAGE; outside pull request 3529,
    Bankaifan's): the heat the walk refuses at the store's limit, engaged
    and unengaged, at the exchange's rounds and at zero rounds (the null),
    beside the combined steps under the floor ``low()`` counts. Exits 1 when
    the control (hot water at p_max on every step) refuses nothing."""
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    from r11_honest_dhw_runs import _combi_solve, low

    floor, slack = 1.0, 1e-9  # the fixture's min_electrical_power, low()'s own slack
    trajectory, dead = tm.ThermalModel.simulate_trajectory_with_dhw, 0
    for label, cost, clamp in (("start_priced", 0.5, False), ("cannot_duty_cycle", 0.0, True),
                               ("unengaged", 0.0, False)):
        for rounds in (optmod._COMBI_EXCHANGE_ROUNDS, 0):
            calls = []

            def recorded(self, *a, **k):
                bound = inspect.signature(trajectory).bind(self, *a, **k)
                calls.append((self, bound.arguments))
                return trajectory(self, *a, **k)

            saved = optmod._COMBI_EXCHANGE_ROUNDS
            tm.ThermalModel.simulate_trajectory_with_dhw, optmod._COMBI_EXCHANGE_ROUNDS = recorded, rounds
            try:
                opt, res, _calls = _combi_solve(cost, clamp)
            finally:
                tm.ThermalModel.simulate_trajectory_with_dhw, optmod._COMBI_EXCHANGE_ROUNDS = trajectory, saved
            space = np.asarray(res.power_schedule, float)
            dhw = np.asarray(res.dhw_power_schedule, float)
            match = [c for c in calls if np.array_equal(np.asarray(c[1]["space_power_schedule"], float), space)
                     and np.array_equal(np.asarray(c[1]["dhw_power_schedule"], float), dhw)]
            tag = f"{label}_rounds{rounds}"
            print(f"RESULT {tag}_replay_matched={int(bool(match))}")
            if not match:
                dead += 1
                continue
            model, kw = match[-1]
            kw = {k: v for k, v in kw.items() if k != "self"}
            total = space + dhw
            counted = np.flatnonzero((total > tm.MIN_RUNNING_DRAW_KW) & (total < floor - slack))
            assert len(counted) == low(total, floor)[0]
            control = _refused_kwh(model, kw, np.full(dhw.size, model.params.max_electrical_power))
            dead += control <= 0.0
            print(f"RESULT {tag}_refused_kwh={_refused_kwh(model, kw):.3f}")
            print(f"RESULT {tag}_control_pmax_refused_kwh={control:.3f}")
            print(f"RESULT {tag}_combined_under_floor={len(counted)}")
            print(f"RESULT {tag}_combined_under_floor_with_hot_water={int(np.sum(dhw[counted] > 0.0))}")
            for i in counted:
                print(f"RESULT {tag}_step{i}_space_kw={space[i]:.9f} dhw_kw={dhw[i]:.9f}"
                      f" shortfall_kw={floor - total[i]:.3e}")
    print(f"RESULT refused_dead_controls={dead}")
    return 1 if dead else 0


def _swapped(fn, old, new):
    """``fn`` recompiled with ``old`` replaced once in its source, over its globals."""
    import inspect
    import textwrap
    src = textwrap.dedent(inspect.getsource(fn))
    assert src.count(old) == 1, (fn.__name__, old)
    ns: dict = {}
    exec(compile(src.replace(old, new), f"<{fn.__name__} mutant>", "exec"), fn.__globals__, ns)
    return ns[fn.__name__]


def _same(a, b):
    return all(x == y or (x != x and y != y) for x, y in zip(a, b))


def arm_equiv():
    floor = tm.COMBI_DHW_EFFECTIVENESS_FLOOR
    cond = "eps = min(1.0, eps) if eps >= COMBI_DHW_EFFECTIVENESS_FLOOR else COMBI_DHW_EFFECTIVENESS_FLOOR"
    mut = _swapped(tm.dhw_store_of, cond, cond.replace(" >= ", " > ", 1))
    tie = _swapped(tm.dhw_store_of, cond, cond.replace(
        "min(1.0, eps) if", "(min(1.0, eps) if eps != COMBI_DHW_EFFECTIVENESS_FLOOR else 0.5) if", 1))
    grid = [0.0, -1.0, math.nextafter(floor, 0.0), floor, math.nextafter(floor, 1.0), 0.5, 0.85,
            1.0, 1.5, math.inf, math.nan]
    rows = [(tm.dhw_store_of(params(eps=e)).effectiveness, mut(params(eps=e)).effectiveness,
             tie(params(eps=e)).effectiveness, e == floor) for e in grid]
    print(f"RESULT equiv_eps_cases={len(rows)}")
    print(f"RESULT equiv_eps_ties={sum(r[3] for r in rows)}")
    print(f"RESULT equiv_eps_differ={sum(not _same((r[0],), (r[1],)) for r in rows)}")
    print(f"RESULT equiv_eps_tie_control_differ_on_ties="
          f"{sum(not _same((r[0],), (r[2],)) for r in rows if r[3])}")
    print(f"RESULT equiv_eps_tie_control_differ_off_ties="
          f"{sum(not _same((r[0],), (r[2],)) for r in rows if not r[3])}")

    step = "    if d_temp > cap:\n        refused, d_temp = (d_temp - cap) * capacity, cap"
    smut = _swapped(tm.store_step, step, step.replace("d_temp > cap", "d_temp >= cap", 1))
    stie = _swapped(tm.store_step, step, "    if d_temp == cap:\n        refused += 1.0\n" + step)
    base = replace(params().dhw_store, capacity_kwh_per_c=1.0, ua_kw_per_c=0.0)
    cases = []
    # Ties: C = 1, no loss and no draw make d_temp the heat in, and the
    # rating's distance over dt an exact binary fraction, so heat == cap exactly.
    for below, dt in ((10.0, 0.5), (4.0, 0.25), (1.0, 1.0)):
        cases.append((base, base.rating_max_temp - below, below / dt, 0.0, 20.0, dt))
    store = params().dhw_store
    for temp in (10.0, 45.0, 60.0, store.rating_max_temp, store.rating_max_temp + 3.0):
        for heat in (-2.0, 0.0, 1.5, 6.0, 40.0):
            for draw in (0.0, 2.0):
                cases.append((store, temp, heat, draw, 15.0, 0.25))
    ties = differ = tie_hit = tie_off = 0
    for c in cases:
        head = tm.store_step(*c)
        d_temp = ((c[2] - c[3] * tm.dhw_draw_scale(c[0].tap_temp_for_store(c[1]), c[0].inlet_c)
                   - c[0].ua_kw_per_c * (c[1] - c[4])) / c[0].capacity_kwh_per_c)
        is_tie = d_temp == max(0.0, c[0].rating_max_temp - c[1]) / max(c[5], 1e-6)
        ties += is_tie
        differ += not _same(head, smut(*c))
        moved = not _same(head, stie(*c))
        tie_hit += moved and is_tie
        tie_off += moved and not is_tie
    print(f"RESULT equiv_step_cases={len(cases)}")
    print(f"RESULT equiv_step_ties={ties}")
    print(f"RESULT equiv_step_differ={differ}")
    print(f"RESULT equiv_step_tie_control_differ_on_ties={tie_hit}")
    print(f"RESULT equiv_step_tie_control_differ_off_ties={tie_off}")

    fl = "    if new_temp < floor:\n        injected, new_temp ="
    fmut = _swapped(tm.store_step, fl, fl.replace("new_temp < floor", "new_temp <= floor", 1))
    ftie = _swapped(tm.store_step, fl, "    if new_temp == floor:\n        injected += 1.0\n" + fl)
    # Floor ties: ambient 8 below the inlet makes the floor 8, and an exact
    # binary heat over dt lands the step on it.
    fcases = [(base, temp, (8.0 - temp) / dt, 0.0, 8.0, dt)
              for temp, dt in ((12.0, 0.5), (9.0, 0.25), (16.0, 1.0))]
    fcases += cases
    fties = fdiffer = fhit = foff = 0
    for c in fcases:
        head = tm.store_step(*c)
        pre = c[1] + min((c[2] - c[3] * tm.dhw_draw_scale(c[0].tap_temp_for_store(c[1]), c[0].inlet_c)
                          - c[0].ua_kw_per_c * (c[1] - c[4])) / c[0].capacity_kwh_per_c,
                         max(0.0, c[0].rating_max_temp - c[1]) / max(c[5], 1e-6)) * c[5]
        is_tie = pre == min(c[0].inlet_c, c[4])
        fties += is_tie
        fdiffer += not _same(head, fmut(*c))
        moved = not _same(head, ftie(*c))
        fhit += moved and is_tie
        foff += moved and not is_tie
    print(f"RESULT equiv_floor_cases={len(fcases)}")
    print(f"RESULT equiv_floor_ties={fties}")
    print(f"RESULT equiv_floor_differ={fdiffer}")
    print(f"RESULT equiv_floor_tie_control_differ_on_ties={fhit}")
    print(f"RESULT equiv_floor_tie_control_differ_off_ties={foff}")


def arm_split_attrs():
    from harness import FakeCoordinator, FakeEntry
    from heatpump_optimizer import climate, sensor

    data = {"dhw_heating_cost": 7.304, "dhw_enabled": True, "current_action": {"mode": "auto"}}
    for kind, combi in (("combi", True), ("separate", False)):
        coord = FakeCoordinator(data, _thermal_params=params(combi=combi),
                                _month_totals={"dhw": (1.0, 1.0), "space": (1.0, 1.0)})
        for cls in (sensor.DHWHeatingCostSensor, sensor.DHWEnergySensor, sensor.DHWCostSensor,
                    climate.HeatPumpOptimizerClimate, sensor.SpaceEnergySensor):
            attrs = getattr(cls(coord, FakeEntry()), "extra_state_attributes", None) or {}
            print(f"RESULT {kind}_{cls.__name__}_dhw_split={int('dhw_split' in attrs)}")


ARMS = {
    "issue": arm_issue, "off_identity": arm_off_identity, "balance": arm_balance,
    "ua_zero": lambda: arm_balance(ua_zero=True), "eps_null": arm_eps_null,
    "legionella_eps": arm_legionella_eps, "lp_flux": arm_lp_flux, "exchange": arm_exchange, "refused": arm_refused,
    "equiv": arm_equiv, "split_attrs": arm_split_attrs,
}

if __name__ == "__main__":
    sys.exit(max([ARMS[name]() or 0 for name in sys.argv[1:] or list(ARMS)]))
