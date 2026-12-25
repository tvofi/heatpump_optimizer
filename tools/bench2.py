#!/usr/bin/env python3
"""Plan cost / comfort / solve-time bench over tests/golden.py SCENARIOS.

  bench.py run --tree DIR --out F.json [--judge DIR] [--rows RE]
                [--serves valve|zones|wood|dhw|away] [--repeat 1] [--jobs 4]
  bench.py compare --a a.json --b b.json --null a2.json [--all]
  bench.py rows [--judge DIR]          (feature coverage of every row)

bench2: `run --set extra` adds rows that are a golden scenario's inputs with
ThermalParameters changed by dataclasses.replace (values built in the judge
tree, instantiated with each process's own classes); state and inputs kept.
  bench2.py rows --set extra [--from F.json]   (act-check of every extra row)
  bench2.py compare --pair base_ grp --a F.json   (base_X against grp*_X in F)
Act-check: counters on the judge replay of the shipped plan, and effect_K, the
largest trajectory difference of that same plan replayed on the unchanged house.
`--set golden` (default) is today's rows.
`--set stress`: rows that push one rarely-binding law each (low outlet ceilings,
joined tanks at cold and hot wood, a drained combi store under 3x draw, the
highest accepted part-load derate, also 20 K colder).

HOW A PLAN IS JUDGED. Two phases, each in its own processes.
1. arm: production (custom_components) comes from --tree; the scenario inputs
   come from the JUDGE tree's golden.capture(), so both arms get one input set
   (the arm's tests/ are never read). The plan is read off the result object.
2. judge: a fresh interpreter imports production from --judge, rebuilds the row
   with golden.capture() (its own solve starved to maxiter=1: only its horizon,
   comfort bounds, hot-water requirement and settlement arguments are kept), then
   replays the arm's space power, DHW power and valve targets through the
   judge's simulate_trajectory[_with_dhw]. The arm's own model grades nothing.

Per row, all from the judge replay:
  cost      energy (judge's _energy_cost_fn: raw prices, PV surplus) + peak
            tariff (_grid_report) + stored-heat settlement (_settle_horizon).
            The verdict metric. `energy_peak` omits the settlement.
  cold_dh   degree-hours under the comfort floor, summed over zones; `hot_dh`
            over the ceiling; `dhw_dh` under the hot-water requirement.
  cpu_s     process_time of the arm's optimize(), BLAS 1 thread, min of --repeat.
  replay_err  max |judge room/DHW temp - arm's published| (K). About 0 when the
            arm's physics equals the judge's; non-zero means the model differs.

VERDICT per row and metric: MOVES when |delta| > max(floor, 2 x null), else
same. cost: floor 1 % of |a| (at least 0.01 money). comfort (cold, hot, dhw):
floor 1 % of a, at least 0.05 degree-hours. cpu: floor 1 %; its null is
max(this row's, 90th percentile over rows), one row's two samples being too few.
A row that errors in one arm only is MOVES.
"""
import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"
os.environ.setdefault("OPENBLAS_CORETYPE", "Haswell")
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"   # never write into a tree
sys.dont_write_bytecode = True

import argparse
import hashlib
import json
import re
import tempfile
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

DEFAULT_JUDGE = "<work>/B"
PLAN_KEYS = ("power_schedule", "dhw_power_schedule", "valve_target_schedule",
             "displace_schedule", "heat_pump_on_schedule", "optimal_setpoints")
G = {}   # per worker

ONE, ONE_ND = "winter_single_dhw", "winter_single_no_dhw"
TWO, TWO_ND = "winter_two_zone_dhw", "winter_two_zone_no_dhw"
GRP2 = (TWO, "shoulder_two_zone", "valve_storage", "valve_upper_direct_slab", "wood_two_tank")
FOUR = (ONE_ND, TWO_ND, "valve_storage", ONE)


def _extra_table():
    """row name -> (golden base, kind)."""
    t = {f"base_{b}": (b, "base") for b in (ONE,) + GRP2}
    t[f"grp1_{ONE}"] = (ONE, "grp")
    t.update({f"grp2_{b}": (b, "grp") for b in GRP2})
    t.update({f"grp3_{b}": (b, "grp3") for b in (TWO, "valve_storage")})
    for kind in ("outlet50", "partload"):
        t.update({f"{kind}_{b}": (b, kind) for b in FOUR})
    t["joined_wood_two_tank"] = ("wood_two_tank", "joined")
    t.update({f"combi_{b}": (b, "combi") for b in (ONE, TWO)})
    t.update({f"cold_direct_{b}": (b, "cold_direct") for b in (ONE, TWO)})
    # the winter pair never refuses (stock emitters outrun the pump there); mild weather does
    t.update({f"cold_direct_{b}": (b, "cold_direct") for b in ("shoulder", "shoulder_two_zone", "mild_windy_rain")})
    t.update({f"roomheat_{b}": (b, "roomheat") for b in (ONE_ND, "valve_storage")})
    return t


def _stress_table():
    t = {f"outlet{c}_{b}": (b, f"outlet{c}") for c in (45, 40) for b in (ONE, TWO, "valve_storage")}
    for b in ("wood_two_tank", "wood_two_tank_smart_write"):
        t.update({f"joined_{tag}{b}": (b, "joined" + tag) for tag in ("", "cold_", "hot_")})
    for b in (ONE, TWO):
        t.update({f"combi_heavy_{b}": (b, "combi_heavy_"), f"combi_drained_{b}": (b, "combi_drained_")})
    for b in (ONE, TWO, "everything_on"):
        t.update({f"partload_{b}": (b, "partmax"), f"partload_cold20_{b}": (b, "partcold")})
    return t


def _changes(job):
    """In a judge-tree worker: (row, base, field -> plain value, room heat)."""
    name, base, kind = job
    from dataclasses import asdict, replace
    from heatpump_optimizer import const
    from heatpump_optimizer.flow_lift import charge_offset_priors
    from heatpump_optimizer.zone_groups import legacy_zone_groups
    from heatpump_optimizer.thermal_model import partload_derate_limit
    import math
    golden = G["golden"]
    p = golden.make(**golden.SCENARIOS[base])["optimizer"].model.params
    c = {}
    if kind in ("grp", "grp3"):
        groups = legacy_zone_groups(p)
        if kind == "grp3":   # the upper floor as two direct groups, 60/40 of every share
            up, low = groups
            halves = []
            for gid, f in (("upper_a", 0.6), ("upper_b", 0.4)):
                halves.append(replace(
                    up, group_id=gid, label=gid, adjacency=(("lower", p.inter_zone_transfer * f),),
                    **{k: getattr(up, k) * f for k in ("thermal_mass_kwh_per_k", "ua_share", "emitter_share",
                                                      "solar_share", "area_share")}))
            groups = (halves[0], low, halves[1])
        c["zone_groups"] = [asdict(g) for g in groups]
    elif kind.startswith("outlet"):
        c["pump_max_outlet_c"] = float(kind[6:])
        c["charge_offset_space_k"], c["charge_offset_dhw_k"] = charge_offset_priors(False, False, float(kind[6:]))
    elif kind == "partload":
        c["cop_partload_derate"] = 0.15
    elif kind in ("partmax", "partcold"):
        limit = min(partload_derate_limit(p.min_electrical_power, p.max_electrical_power),
                    const.MAX_HEAT_PUMP_COP_PARTLOAD_DERATE)
        c["cop_partload_derate"] = math.nextafter(limit, 0.0)
        if kind == "partcold":
            c["_shift"] = -20.0
    elif kind.startswith("joined"):
        c.update(tank_coupling=const.TANK_COUPLING_JOINED, pump_inlet=const.PUMP_INLET_JOINING_PIPE)
        wood = {"joinedcold_": 30.0, "joinedhot_": 85.0}.get(kind)
        if wood:
            c["_state"] = dict(wood_tank_temperature=wood)
    elif kind.startswith("combi"):
        if kind != "combi":
            start = 30.0 if kind == "combi_heavy_" else 12.0
            c["dhw_daily_consumption"] = 3 * p.dhw_daily_consumption
            c["_state"] = dict(buffer_tank_temperature=start, dhw_temperature=start)
        c.update(mixing_valve_mode="manual", buffer_tank_volume=500.0, dhw_combi_tank_enabled=True, cop_flow_carnot=True)
        c["charge_offset_space_k"], c["charge_offset_dhw_k"] = charge_offset_priors(False, True, p.pump_max_outlet_c)
    elif kind == "cold_direct":
        c["flow_heat_c"] = 38.0
    elif kind == "roomheat" and base == ONE_ND:   # no golden one-zone valve house
        c.update(mixing_valve_mode="manual", buffer_tank_volume=750.0, cop_flow_carnot=True)
    return name, (base, c, kind == "roomheat")


def _apply(params, changes):
    """``dataclasses.replace`` with this process's own classes."""
    from dataclasses import replace
    c = {k: v for k, v in changes.items() if not k.startswith("_")}
    if "zone_groups" in c:
        from heatpump_optimizer.zone_groups import ZoneGroupSpec
        c["zone_groups"] = tuple(ZoneGroupSpec(**g) for g in c["zone_groups"])
    new = replace(params, **c)
    for k, v in c.items():
        if k != "zone_groups" and getattr(new, k) != v:
            raise ValueError(f"{k}={v!r} refused by the parameters ({getattr(new, k)!r})")
    if new.zone_groups and len(new.zone_loss_ratios) != len(new.zone_groups):
        raise ValueError("zone_loss_ratios length does not match zone_groups")
    return new


def _room_heat(inputs):
    """1 kW from 17:00 to 22:00 on the upper floor, through the production field."""
    import numpy as np
    from dataclasses import replace
    fc, start = inputs.forecast, inputs.start_time
    n = len(fc.prices)
    hour = (start.hour + start.minute / 60 + np.arange(n) * 0.25) % 24
    rk = np.zeros((n, 2))
    rk[(hour >= 17) & (hour < 22), 0] = 1.0
    return replace(inputs, forecast=replace(fc, room_heat_kw=rk))


def _count(key, value):
    if G.get("counting") is not None:
        G["counting"][key] = G["counting"].get(key, 0.0) + float(value)


def _instrument():
    """Counters on the judge's own functions, live only while G["counting"] is a dict."""
    import numpy as np
    from dataclasses import replace
    from heatpump_optimizer import cop_law, thermal_model as tm, valve_store as vs, zone_physics as zp

    def wrap(fname, mods, after):
        for m in mods:
            real = getattr(m, fname, None)
            if real is None:
                continue

            def w(*a, _real=real, **kw):
                out = _real(*a, **kw)
                if G.get("counting") is not None:
                    after(_real, out, a, kw)
                return out
            setattr(m, fname, w)

    wrap("simulate_nzone", (tm, zp), lambda f, o, a, kw: _count("nzone_calls", 1))
    wrap("direct_excess_kw", (tm, vs, zp), lambda f, o, a, kw: _count("refused_kwh", np.sum(o) * a[5]))

    def outlet(f, o, a, kw):
        ceiling = a[2] if len(a) > 2 else kw.get("ceiling_c")
        if ceiling is not None:
            _count("outlet_cop_clamped", np.sum(o < f(a[0], a[1])))
    wrap("charging_outlet_c", (tm, vs), outlet)
    wrap("outlet_bounded_kw", (tm,), lambda f, o, a, kw: _count("outlet_dhw_step_bound", o < a[2]))
    wrap("dhw_heat_cap_kw", (tm, vs), lambda f, o, a, kw: o is None or _count("outlet_dhw_taper", np.sum(o < a[0])))

    def tank(f, o, a, kw):
        if a[0].pump_max_outlet_c is not None:
            free = f(replace(a[0], pump_max_outlet_c=None), *a[1:], **kw)
            _count("outlet_tank_refused_kwh", np.sum(np.asarray(o[1]) - free[1]) * a[5])
    wrap("tank_charge_rate", (tm, vs, zp), tank)

    def partload(f, o, a, kw):
        if a[0].cop_partload_derate:
            _count("partload_steps", np.sum(np.asarray(o) < 1))
    wrap("partload_factor", (tm, vs, zp), partload)
    wrap("coupling_flux_kw", (vs,), lambda f, o, a, kw: _count("joined_flux_kwh", np.sum(o) * a[6]))
    wrap("combi_dhw_net_kw", (tm,), lambda f, o, a, kw: _count("combi_dhw_kwh", abs(o) * kw["dt_hours"]))

    def floored(f, o, a, kw):   # the step's re-floor, apart from the one inside combi_dhw_net_kw
        site = "net" if sys._getframe(2).f_code.co_name == "combi_dhw_net_kw" else "step"
        _count(f"combifloor_{site}_bound", np.sum(np.asarray(o) != np.asarray(a[2])))
    wrap("combi_net_floored_kw", (tm, zp), floored)
    wrap("derated_factor", (cop_law,), lambda f, o, a, kw: _count("copfloor_bound", np.sum(np.asarray(o) != a[1])))

    def inverse(f, o, a, kw):
        cop = a[3] if len(a) > 3 else kw.get("cop")
        if cop is not None and a[0].cop_partload_derate:
            free = f(a[0], a[1], a[2] if len(a) > 2 else kw.get("hours", 1.0), None,
                     a[4] if len(a) > 4 else kw.get("beside_kw", 0.0))
            _count("copfloor_inverse_bound", np.sum(np.asarray(o) != np.asarray(free)))
    wrap("power_for_heat_per_cop_kw", (tm,), inverse)


def _init(prod, judge, warm):
    os.chdir(tempfile.mkdtemp(prefix="bench-"))  # golden inserts relative paths
    prod, judge = os.path.realpath(prod), os.path.realpath(judge)
    sys.path[:0] = [f"{prod}/custom_components", f"{judge}/tests/hastub", f"{judge}/tests"]
    import heatpump_optimizer
    assert os.path.realpath(heatpump_optimizer.__file__).startswith(prod + "/"), heatpump_optimizer.__file__
    import golden
    from heatpump_optimizer import optimizer as om
    G.update(golden=golden, om=om)
    if warm and os.environ.get("BENCH_SOLVE_COUNT"):
        _instrument()   # counts the law over the solver's own evaluations too; CPU is then not comparable
        G["solve_count"] = True
    plain_make = golden.make

    def make(**spec):
        built = plain_make(**spec)
        changes = (G.get("extra") or ({}, False))[0]
        if changes:
            old = built["optimizer"]
            built["optimizer"] = om.HeatPumpOptimizer(
                om.ThermalModel(_apply(old.model.params, changes)), old.config)
            for k, v in changes.get("_state", {}).items():
                setattr(built["state"], k, v)
            if "_shift" in changes:
                built["outdoor"] = built["outdoor"] + changes["_shift"]
                built["state"].outdoor_temperature += changes["_shift"]
        return built
    golden.make = make
    cls = om.HeatPumpOptimizer
    solve = cls.optimize

    def optimize(self, *, inputs):
        if (G.get("extra") or ({}, False))[1]:
            inputs = _room_heat(inputs)
        t = time.process_time()
        res = solve(self, inputs=inputs)
        G.update(cpu=time.process_time() - t, res=res, opt=self)
        return res
    cls.optimize = optimize
    if warm:
        _capture("horizon_6h")   # first-call imports are not a row's CPU
    else:
        multi = om._multi_start_minimize

        def starved(*a, **kw):
            kw["maxiter"] = 1
            return multi(*a, **kw)
        om._multi_start_minimize = starved
        settle = cls._settle_horizon

        def keep(self, *a, **kw):
            G["settle"] = (a, kw)
            return settle(self, *a, **kw)
        cls._settle_horizon, G["settle_fn"] = keep, settle
        _instrument()


def _capture(name, extra=None):
    G.pop("res", None)
    G["extra"] = extra
    try:
        G["golden"].capture(name, G["golden"].SCENARIOS[name])
    except SystemExit as err:          # golden's physical invariants
        if "res" not in G:
            raise
        return str(err)
    return None


def _describe(job):
    name, (base, changes, rk) = job
    G["extra"] = (changes, rk)
    spec = G["golden"].SCENARIOS[base]
    built = G["golden"].make(**spec)
    p, cfg = built["optimizer"].model.params, built["optimizer"].config
    state = built["state"]
    tags = []
    if p.mixing_valve_mode not in (None, "none"):
        tags.append("valve")
    if p.two_zone_enabled or p.nzone_active:
        tags.append("zones")
    if p.two_tank_modelled or state.external_heat_active:
        tags.append("wood")
    if p.dhw_enabled:
        tags.append("dhw")
    # away: a setback-level comfort target, or a holiday calendar
    if built["optimizer"].config.target_temp <= 17 or getattr(cfg, "holiday_dates", None):
        tags.append("away")
    zones = 1 + bool(p.two_zone_enabled)
    if p.nzone_active:
        zones = len(p.zone_heat_losses)
    info = dict(serves=tags, zones=zones, valve=str(p.mixing_valve_mode),
                tank_l=p.buffer_tank_volume, store=bool(p.buffer_is_store),
                two_tank=bool(p.two_tank_modelled), coil=bool(p.dhw_coil_active),
                combi=bool(p.dhw_store.combi), layout=str(p.topology_layout))
    return name, info


def _arm(job):
    name, (base, changes, rk), repeat = job
    try:
        cpus = []
        for i in range(repeat):
            G["counting"] = {} if G.get("solve_count") else None
            warn = _capture(base, (changes, rk))
            solved, G["counting"] = G["counting"], None
            cpus.append(G["cpu"])
            if i == 0:
                res = G["res"]
                plan = {k: (None if getattr(res, k) is None else list(getattr(res, k))) for k in PLAN_KEYS}
                out = dict(act_solve=solved, plan=plan, predicted_cost=float(res.predicted_cost), status=res.status,
                           invariant=warn,
                           room=list(res.upper_temp_trajectory) + list(res.lower_temp_trajectory)
                           + list(res.room_temp_trajectory),
                           dhw=list(res.dhw_temp_trajectory or []),
                           stores=[list(res.buffer_temp_trajectory or []), list(res.wood_temp_trajectory or [])])
        blob = json.dumps({k: _round(v) for k, v in out["plan"].items()}, sort_keys=True)
        out.update(hash=hashlib.sha256(blob.encode()).hexdigest()[:16], cpu_s=min(cpus))
        return name, out
    except BaseException as err:   # noqa: B902 - a broken arm is a finding
        return name, dict(error=f"{type(err).__name__}: {err}", trace=traceback.format_exc()[-1500:])


def _round(v):
    return None if v is None else [round(float(x), 6) for x in v]


def _judge(job):
    name, (base, changes, rk), arm = job
    if "error" in arm:
        return name, arm
    try:
        import numpy as np
        om = G["om"]
        G.pop("settle", None)
        _capture(base, (changes, rk))
        opt = G["opt"]
        (h, weather, targets, base_end, _old_end, base_cost), kw = G["settle"]
        model, n, dt, plan = opt.model, h.n_steps, h.dt, arm["plan"]
        space = np.asarray(plan["power_schedule"], dtype=float)
        dhw = np.asarray(plan["dhw_power_schedule"] or np.zeros(len(space)), dtype=float)
        if len(space) != n:
            raise ValueError(f"plan has {len(space)} steps, judge horizon {n}")
        valve = plan["valve_target_schedule"]
        valve = None if not valve else np.asarray(valve, dtype=float)
        counting = G["counting"] = {} if changes or rk else None
        if model.params.dhw_enabled:
            end = []
            tr = model.simulate_trajectory_with_dhw(
                h.initial_state, space, dhw, weather, step_hours=h.step_hours, dt_hours=dt,
                valve_targets=valve, end_state=end)
            room, _, up, low, tank = tr[:5]
            end = end[0]
        else:
            tr = model.simulate_trajectory(h.initial_state, space, weather, dt_hours=dt,
                                           valve_targets=valve, step_hours=h.step_hours)
            room, _, up, low = tr[:4]
            tank = None
            end = opt._replay_end_state(h.initial_state, space, weather, dt, valve_targets=valve)
        G["counting"] = None
        traj = np.concatenate([up, low, room] + ([] if tank is None else [tank]))
        if counting is not None:
            if model.params.cop_partload_derate:
                counting["two_leg_steps"] = float(np.sum((space > 1e-9) & (dhw > 1e-9)))
            if rk and weather.room_heat_kw is not None:
                counting["room_heat_kwh"] = float(np.sum(weather.room_heat_kw) * dt)
            counting["effect_K"] = _effect(base, space, dhw, valve, traj)
        zones = [up, low] if model.params.two_zone_enabled else [room]
        cold = sum(np.maximum(0, h.temp_min_bounds - z[1:]).sum() for z in zones) * dt
        hot = sum(np.maximum(0, z[1:] - h.temp_max_bounds).sum() for z in zones) * dt
        short = 0.0
        if tank is not None and opt._dhw_requirement is not None:
            short = np.maximum(0, np.asarray(opt._dhw_requirement)[:n] - tank[1:n + 1]).sum() * dt
        total = space + dhw
        grid = opt._grid_report(total, opt.config.baseline_load_array(n), dt, h.start_time, h.compressor_running)
        money = float(opt._energy_cost_fn(h.money_prices, dt)(total)) + grid["peak_cost"]
        settle = G["settle_fn"](opt, h, weather, targets, om._sharing_wood_side(base_end, end), end, base_cost, **kw)
        mine = np.concatenate([up, low, room])
        err = 0.0
        if len(arm["room"]) == len(mine):
            err = float(np.max(np.abs(np.asarray(arm["room"]) - mine)))
        if tank is not None and len(arm["dhw"]) == len(tank):
            err = max(err, float(np.max(np.abs(np.asarray(arm["dhw"]) - tank))))
        row = {k: arm[k] for k in ("hash", "cpu_s", "predicted_cost", "status", "invariant", "plan", "act_solve")}
        row.update(cost=money + float(settle), energy_peak=money, settlement=float(settle),
                   kwh=float(total.sum() * dt), starts=grid["starts"], cold_dh=float(cold),
                   hot_dh=float(hot), dhw_dh=float(short), replay_err=err,
                   dhw_min=None if tank is None else float(tank.min()),
                   store_err=_store_err(arm["stores"], tr[5:7] if tank is not None else (tr[4], tr[6])),
                   act=counting, traj=[round(float(v), 6) for v in traj])
        return name, row
    except BaseException as err:   # noqa: B902
        G["counting"] = None
        return name, dict(error=f"judge: {type(err).__name__}: {err}", trace=traceback.format_exc()[-1500:])


def _store_err(arm, judge):
    """Max |buffer or wood temperature the arm published - the judge's|, K."""
    import numpy as np
    return max((float(np.max(np.abs(np.asarray(x) - np.asarray(y))))
                for x, y in zip(arm, judge) if y is not None and len(x) == len(y)), default=0.0)


def _effect(base, space, dhw, valve, traj):
    """The same plan replayed on the unchanged house: max |difference|, K."""
    import numpy as np
    G.pop("settle", None)
    _capture(base)
    model = G["opt"].model
    (h, weather, *_), _kw = G["settle"]
    if model.params.dhw_enabled:
        tr = model.simulate_trajectory_with_dhw(h.initial_state, space, dhw, weather, step_hours=h.step_hours,
                                                dt_hours=h.dt, valve_targets=valve)
        room, _, up, low, tank = tr[:5]
    else:
        tr = model.simulate_trajectory(h.initial_state, space, weather, dt_hours=h.dt,
                                       valve_targets=valve, step_hours=h.step_hours)
        room, _, up, low = tr[:4]
        tank = None
    other = np.concatenate([up, low, room] + ([] if tank is None else [tank]))
    if len(other) != len(traj):   # hot water on one side only: compare the floors
        other, traj = other[:3 * len(room)], traj[:3 * len(room)]
    return float(np.max(np.abs(other - traj)))


def _pool(jobs, prod, judge, warm):
    return ProcessPoolExecutor(jobs, mp_context=get_context("spawn"), initializer=_init,
                               initargs=(prod, judge, warm))


def _golden_names(judge):
    import ast
    tree = ast.parse(open(f"{judge}/tests/golden.py").read())
    return next([k.value for k in n.value.keys] for n in tree.body
                if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", "") == "SCENARIOS")


def _features(judge, which):
    """(row -> spec, row -> coverage)."""
    with _pool(1, judge, judge, False) as ex:
        ex.submit(int).result()
        if which == "golden":
            specs = {n: (n, {}, False) for n in _golden_names(judge)}
        else:
            table = _extra_table() if which == "extra" else _stress_table()
            specs = dict(ex.map(_changes, [(n, b, k) for n, (b, k) in table.items()]))
        return specs, dict(ex.map(_describe, specs.items()))


def run(a):
    t0 = time.time()
    specs, info = _features(a.judge, a.set)
    names = [n for n in info if (not a.rows or re.search(a.rows, n))
             and (not a.serves or a.serves in info[n]["serves"])]
    if not names:
        sys.exit("no rows selected")
    with _pool(a.jobs, a.tree, a.judge, True) as ex:
        arms = dict(ex.map(_arm, [(n, specs[n], a.repeat) for n in names]))
    with _pool(a.jobs, a.judge, a.judge, False) as ex:
        rows = dict(ex.map(_judge, [(n, specs[n], arms[n]) for n in names]))
    for n in names:
        rows[n]["features"] = info[n]
    wall = time.time() - t0
    with open(a.out, "w") as f:
        json.dump(dict(tree=a.tree, judge=a.judge, repeat=a.repeat, jobs=a.jobs, wall_s=wall, rows=rows), f)
    bad = {n: r["error"] for n, r in rows.items() if "error" in r}
    ok = [r for r in rows.values() if "error" not in r]
    print(f"RESULT run rows={len(names)} errors={len(bad)} wall_s={wall:.1f} "
          f"cpu_s={sum(r['cpu_s'] for r in ok):.1f} max_replay_err_K={max((r['replay_err'] for r in ok), default=0):.2e} "
          f"invariant_rows={sum(1 for r in ok if r['invariant'])} out={a.out}")
    for n, e in bad.items():
        print(f"RESULT error {n}: {e[:200]}")


METRICS = (("cost", 0.01), ("cold_dh", 0.05), ("hot_dh", 0.05), ("dhw_dh", 0.05))


def pair(a):
    """Within one json: each base_X row against every <prefix>*_X row."""
    prefix, other = a.pair
    R = json.load(open(a.a))["rows"]
    print(f"{'row':34} {'plan':4} {'cost_base':>9} {'cost':>9} {'dcost%':>7} {'dcold':>7} {'dhot':>7} {'ddhw':>7} "
          f"{'traj_K':>7} {'cpu_x':>5}")
    n = 0
    for name, y in R.items():
        m = re.match(rf"{re.escape(other)}\d*_(.+)$", name)
        if not m or prefix + m[1] not in R:
            continue
        x = R[prefix + m[1]]
        n += 1
        if "error" in x or "error" in y:
            print(f"{name:34} ERROR {x.get('error') or y.get('error')}")
            continue
        k = (f"{max(abs(p - q) for p, q in zip(x['traj'], y['traj'])):7.3f}"
             if len(x["traj"]) == len(y["traj"]) else "    n/a")
        print(f"{name:34} {'same' if x['hash'] == y['hash'] else 'diff':4} {x['cost']:9.3f} {y['cost']:9.3f} "
              f"{100 * (y['cost'] - x['cost']) / max(abs(x['cost']), 1e-9):7.2f} {y['cold_dh'] - x['cold_dh']:7.2f} "
              f"{y['hot_dh'] - x['hot_dh']:7.2f} {y['dhw_dh'] - x['dhw_dh']:7.2f} {k} {y['cpu_s'] / x['cpu_s']:5.2f}")
    print(f"RESULT pairs={n}")


def compare(a):
    if a.pair:
        return pair(a)
    if not (a.b and a.null):
        sys.exit("compare needs --a --b --null, or --pair with --a")
    A, B, N = (json.load(open(p))["rows"] for p in (a.a, a.b, a.null))
    names = [n for n in A if n in B and n in N]
    if not names:
        sys.exit("no common rows")
    missing = (set(A) | set(B)) - set(names)
    ok = [n for n in names if not any("error" in X[n] for X in (A, B, N))]
    nulls = sorted(abs(N[n]["cpu_s"] / A[n]["cpu_s"] - 1) for n in ok)
    cpu_p90 = nulls[int(0.9 * (len(nulls) - 1))] if nulls else 0.0
    moved = {k: [] for k, _ in METRICS + (("cpu", 0),)}
    spread = {k: 0.0 for k in moved}
    plans_diff, null_plans_diff = 0, 0
    print(f"{'row':28} {'plan':5} {'cost_a':>9} {'dcost%':>8} {'dcold':>7} {'dhot':>7} {'ddhw':>7} {'cpu_b/a':>7}  verdict")
    for n in names:
        if n not in ok:
            state = ["err" if "error" in X[n] else "ok" for X in (A, B, N)]
            moved["cost"].append(n)
            print(f"{n:28} ERROR a/b/null={'/'.join(state)}  MOVES")
            continue
        x, y, z = A[n], B[n], N[n]
        same = x["hash"] == y["hash"]
        plans_diff += not same
        null_plans_diff += x["hash"] != z["hash"]
        flags = []
        for k, floor in METRICS:
            noise = abs(z[k] - x[k])
            spread[k] = max(spread[k], noise)
            if abs(y[k] - x[k]) > max(floor, 0.01 * abs(x[k]), 2 * noise):
                moved[k].append(n)
                flags.append(k)
        noise = abs(z["cpu_s"] / x["cpu_s"] - 1)
        spread["cpu"] = max(spread["cpu"], noise)
        ratio = y["cpu_s"] / x["cpu_s"]
        if abs(ratio - 1) > max(0.01, 2 * max(noise, cpu_p90)):
            moved["cpu"].append(n)
            flags.append("cpu")
        dc = 100 * (y["cost"] - x["cost"]) / max(abs(x["cost"]), 1e-9)
        verdict = f"MOVES({','.join(flags)})" if flags else "same"
        if a.all or flags or not same:
            print(f"{n:28} {'same' if same else 'diff':5} {x['cost']:9.3f} {dc:8.2f} {y['cold_dh'] - x['cold_dh']:7.2f} "
                  f"{y['hot_dh'] - x['hot_dh']:7.2f} {y['dhw_dh'] - x['dhw_dh']:7.2f} {ratio:7.2f}  {verdict}")
    print("(rows with an unchanged plan and no MOVES are omitted; --all prints them)")
    tot = {k: (sum(A[n][k] for n in ok), sum(B[n][k] for n in ok), sum(N[n][k] for n in ok))
           for k in ("cost", "cold_dh", "hot_dh", "dhw_dh", "kwh", "cpu_s")}
    for k, (va, vb, vn) in tot.items():
        d = vb - va
        floor = {"cpu_s": 0.0}.get(k, 0.05)
        verdict = "MOVES" if abs(d) > max(floor, 0.01 * abs(va), 2 * abs(vn - va)) else "same"
        print(f"RESULT total {k}: a={va:.3f} b={vb:.3f} delta={d:+.3f} ({100 * d / max(abs(va), 1e-9):+.2f}%) "
              f"null={vn - va:+.3f} {verdict}")
    print(f"RESULT null rows={len(ok)} plans_differ={null_plans_diff} max_spread cost={spread['cost']:.4g} "
          f"cold_dh={spread['cold_dh']:.4g} hot_dh={spread['hot_dh']:.4g} dhw_dh={spread['dhw_dh']:.4g} "
          f"cpu_row_max={100 * spread['cpu']:.0f}% cpu_row_p90={100 * cpu_p90:.0f}%")
    print(f"RESULT ab rows={len(names)} plans_differ={plans_diff} " +
          " ".join(f"moves_{k}={len(v)}" for k, v in moved.items()) +
          (f" unmatched_rows={len(missing)}" if missing else ""))
    plan_moves = sorted(set().union(*(moved[k] for k, _ in METRICS)))
    print(f"RESULT verdict cost/comfort: {'MOVES ' + ','.join(plan_moves) if plan_moves else 'same'}")
    print(f"RESULT verdict cpu: {'MOVES ' + ','.join(moved['cpu']) if moved['cpu'] else 'same'}")


def rows(a):
    if a.set != "golden":
        return extra_rows(a)
    info = _features(a.judge, "golden")[1]
    for n, i in info.items():
        print(f"{n:28} serves={','.join(i['serves']) or '-':22} zones={i['zones']} valve={i['valve']} "
              f"tank={i['tank_l']:.0f} store={i['store']:d} two_tank={i['two_tank']:d} coil={i['coil']:d} "
              f"combi={i['combi']:d} layout={i['layout']}")
    print(f"RESULT rows={len(info)}")


def extra_rows(a):
    path = a.from_
    if not path:
        path = tempfile.mktemp(suffix=".json")
        run(argparse.Namespace(judge=a.judge, tree=a.judge, out=path, rows=None, serves=None, repeat=1,
                               jobs=a.jobs, set=a.set))
    R = json.load(open(path))["rows"]
    for n, r in R.items():
        if "error" in r:
            print(f"{n:34} CANNOT BUILD: {r['error'][:150]}")
            continue
        i, act = r["features"], r["act"] or {}
        shown = " ".join(f"{k}={v:.3g}" for k, v in act.items() if v > 1e-9 or k == "effect_K")
        print(f"{n:34} zones={i['zones']} valve={i['valve']} two_tank={i['two_tank']:d} combi={i['combi']:d} "
              f"| {shown or '-'}{' INVARIANT' if r['invariant'] else ''}")
    print(f"RESULT rows={len(R)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--tree", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--rows")
    r.add_argument("--serves", choices="valve zones wood dhw away".split())
    r.add_argument("--repeat", type=int, default=1)
    r.add_argument("--jobs", type=int, default=4)
    c = sub.add_parser("compare")
    c.add_argument("--a", required=True)
    c.add_argument("--b")
    c.add_argument("--null")
    c.add_argument("--pair", nargs=2, metavar=("BASE_PREFIX", "OTHER_PREFIX"))
    c.add_argument("--all", action="store_true")
    s = sub.add_parser("rows")
    for p in (r, s):
        p.add_argument("--judge", default=DEFAULT_JUDGE)
        p.add_argument("--set", choices=("golden", "extra", "stress"), default="golden")
    s.add_argument("--from", dest="from_")
    s.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    for k in ("tree", "out", "judge"):
        if getattr(a, k, None):
            setattr(a, k, os.path.abspath(getattr(a, k)))
    {"run": run, "compare": compare, "rows": rows}[a.cmd](a)


if __name__ == "__main__":
    main()
