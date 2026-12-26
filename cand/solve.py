"""Is any house worse on one tree than on another? The rows, one tree's plans for them, and any plan played on one tree's plant.

solve.py rows TREE OUT                 write the population as configs, made in TREE (the newer one)
solve.py extra ROWS OUT                write the second set: twelve of those installs, each with ten things a day can bring
solve.py run TREE ROWS OUT K/N [SETS]  solve every N-th row from K in TREE, one JSON line per row and price variant; beside
                                       OUT, in OUT.calls, the walk TREE published each row's first plan with
solve.py play TREE CALLS_GLOB PLANS_GLOB OUT
                                       walk every plan through TREE's thermal model and price it with TREE's own objective, on
                                       TREE's weather, draws and start for that row: one yardstick for the plans of both trees
solve.py next TREE CALLS_GLOB PLANS_GLOB LISTED ROWS
                                       what the end heat is really worth: for the rows compare.py listed, what each tree's plan
                                       costs without any price on its end heat, plus TREE's whole objective for the same day
                                       again, solved from where that plan ends. Whichever price of end heat is right, this one
                                       has been paid

Three sets. "table": the 51 combi houses of the tank-credit table (20 cells, 31 drawn). "matrix": every row of
tests/generality_matrix.py. "install": every install of tests/plant_cells.py. The last two are solved a whole day at
15 minutes, not the smoke test's single hour. Four price variants per row: as given, and three that differ by about
one part in a million, the null control: what they move is noise.
"""
import json
import os
import random
import sys
import time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"
what, tree = sys.argv[1:3]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # rule.py; cycle.py and cost.py, which run this text, add its directory themselves
import pickle
rest = [os.path.abspath(p) for p in sys.argv[3:5]]
ROWS_IN = os.path.abspath(tree)
os.chdir(tree if os.path.isdir(tree) else ".")  # `extra` is given a file and runs in a tree
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import dataclasses
import warnings
import settings
from datetime import datetime, timedelta

import numpy as np

import rule  # noqa: E402
from profiles import prices as price_day, solve_inputs, weather
from heatpump_optimizer import optimizer as O, thermal_model as TM

START = datetime(2026, 1, 15)
SHAPES = None


def table():
    rng = random.Random(4871)
    houses = [(rng.choice((250.0, 300.0, 500.0, 750.0, 1000.0)), rng.choice((0.18, 0.20, 0.22)), rng.choice((-3.0, 0.0, 3.0, 5.0, 9.0)),
               rng.choice(("steps", "wide steps", "wave", "two dips", "flat")), 12 if i % 3 else 24, rng.choice((21.2, 21.3, 21.5, 23.0)), 55.0 if i % 4 else None) for i in range(31)]
    cells = [(300.0, 0.2, 0.0, k, 12, c, lim) for lim in (55.0, None) for k in ("steps", "wide steps") for c in (21.1, 21.2, 21.3, 21.5, 23.0)]
    return [("table", f"cell {i}", r) for i, r in enumerate(cells)] + [("table", f"house {i}", r) for i, r in enumerate(houses)]


def day(kind, n):
    t = np.arange(n) / 4
    return {"steps": np.where(t % 24 < 4, 0.5, 1.5), "wide steps": np.where(t % 24 < 4, 0.1, 6.0), "wave": 1.0 + 0.6 * np.sin(2 * np.pi * (t - 3) / 12),
            "two dips": np.where((t % 12 > 2) & (t % 12 < 5), 0.4, 1.4), "flat": np.full(n, 1.2)}[kind]


def rows(out):
    import generality_matrix as M
    import plant_cells
    axes, _, spec = M.load_population()
    got = [list(r) for r in table()]
    shapes, climates = axes["price_shape"], axes["climate"]
    for i, r in enumerate(M.generate_covering_array(axes)):
        got.append(["matrix", f"row {i}", {"config": M.row_to_config(r, spec), "price": r["price_shape"], "climate": r["climate"]}])
    for i, (label, cfg) in enumerate(plant_cells.cells()):
        base = M.house(two_zone=False, dhw=False)
        got.append(["install", f"{i} {label}", {"config": {**base, **cfg}, "price": shapes[i % len(shapes)], "climate": climates[(i // len(shapes)) % len(climates)]}])
    with open(out, "w") as f:
        json.dump(got, f, default=str)
    print("rows", len(got), {s: sum(g[0] == s for g in got) for s in ("table", "matrix", "install")})


#: Twelve installs that differ in what makes heat, stores it and gives it off, by the start of their label.
HOMES = ("minimal", "minimal + vvc pump", "minimal + pump outlet 55 C, combi", "minimal + emitters radiators/floor", "minimal + tanks 120/120/60 L", "two tank",
         "two tank + wood coil", "two tank + tanks 3000/3000/1500 L", "two tank + valve smart_write", "minimal + hybrid",
         "no_valve/zones=True/wood=False/dhw=separate/buffer=absent/valve=False", "valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True")
WINTER = (("winter_typical", "winter_cold"), ("winter_moderate", "winter_mild"), ("winter_narrow", "winter_cold"), ("shoulder", "shoulder"))
#: What a day can bring beside the house: overrides of the optimizer's config ("cfg"), of the learned parameters ("params"),
#: limits and series by name (built in ``brought``), and the number of days re-solved every six hours.
DAYS = {"pins": {"bring": ["pins"]}, "away": {"cfg": {"target_temp": 17.0, "min_temp": 15.0, "comfort_temp_day": 17.0, "comfort_temp_night": 17.0}},
        "quiet hours": {"bring": ["quiet"]}, "grid fee": {"bring": ["fee"]}, "learned leaky, pump worse": {"params": {"house_heat_loss_scale": 1.3, "cop_scale": 0.8}},
        "learned tight, pump better": {"params": {"house_heat_loss_scale": 0.75, "cop_scale": 1.15}}, "start price": {"cfg": {"cycling_cost": 1.0}},
        "power tariff": {"cfg": {"peak_price_per_kw": 60.0}}, "own solar": {"bring": ["solar"], "cfg": {"pv_export_price": 0.3}}, "two days": {"days": 2}}


def extra(src, out):
    installs = {r[1].split(" ", 1)[1]: r[2] for r in json.load(open(src)) if r[0] == "install"}
    got = []
    for i, home in enumerate(HOMES):
        for j, (day_name, add) in enumerate(DAYS.items()):
            price, climate = WINTER[(i + j) % len(WINTER)]
            got.append(["extra", f"{home}, {day_name}", {"config": installs[home]["config"], "price": price, "climate": climate, "add": add}])
    with open(out, "w") as f:
        json.dump(got, f)
    print("rows", len(got))


def brought(names, n):
    """Limits and series of a day: the pump pinned off 06-09 and on 13-15 with hot water off 17-20, off 22-06, 3 kW of sun at noon."""
    t = np.arange(n) / 4 % 24
    out = {}
    if "pins" in names:
        out["space_pins"] = np.where((t >= 6) & (t < 9), 0.0, np.where((t >= 13) & (t < 15), 1.0, np.nan))
        out["dhw_pins"] = np.where((t >= 17) & (t < 20), 0.0, np.nan)
    if "quiet" in names:
        out["off_steps"] = (t >= 22) | (t < 6)
    if "solar" in names:
        out["pv_surplus"] = np.maximum(0.0, 3.0 * np.sin(np.pi * (t - 8.0) / 8.0)) * ((t >= 8) & (t < 16))
    return out


def problem(kind, w):
    """The model, the optimizer's config, the state and the series of one row."""
    if kind == "table":
        from plant_cells import cell_state
        volume, loss, out, prices, hours, ceiling, outlet = w
        n = hours * 4
        cfg, params = settings.received({"mixing_valve_mode": "manual", "dhw_enabled": True, "dhw_combi_tank_enabled": True, "buffer_tank_volume": volume, "buffer_max_temperature": 70.0,
                                                  "house_heat_loss_coefficient": loss, **({"heat_pump_max_outlet_temp": outlet} if outlet else {})}, START, n)
        cfg = dataclasses.replace(cfg, horizon_hours=hours, time_step_minutes=15, target_temp=21.0, min_temp=20.7, max_temp=ceiling)
        return params, cfg, cell_state(50.0, None), day(prices, n), np.full(n, out), np.zeros(n), np.zeros(n), np.zeros(n)
    c = w["config"]
    if "config" in c:
        raise ValueError("a row's house is wrapped in another row: its settings would be lost and the program's defaults solved")
    add = w.get("add", {})
    cfg, params = settings.received(c, START)
    params = dataclasses.replace(params, **add.get("params", {}))
    cfg = dataclasses.replace(cfg, horizon_hours=24, time_step_minutes=15, **add.get("cfg", {}))
    settings.refuse_unstated(c, cfg, params, named={**add.get("cfg", {}), **add.get("params", {})})
    ot, wi, ra, so = (np.asarray(x, dtype=float)[:96] for x in weather(w["climate"], START))
    combi = bool(getattr(params, "combi_tank_active", False))
    state = TM.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]), dhw_temperature=50.0,
                            dhw_hours_since_legionella=add.get("hours", 20.0), upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                            buffer_tank_temperature=50.0 if combi else 40.0, wood_tank_temperature=45.0 if params.wood_tank_configured else None)
    px = np.asarray(price_day(w["price"], START), dtype=float)[:96]
    if "fee" in add.get("bring", ()):
        px = px + np.where((np.arange(96) >= 24) & (np.arange(96) < 88), 0.75, 0.15)
    return params, cfg, state, px, ot, wi, ra, so


#: The walks made since the last solve began: the published plan's is found among them by its room temperatures.
WALKS = []
KEYS = ("room", "slab", "upper", "lower")


def noted(name, fields):
    real = getattr(TM.ThermalModel, name)

    def walk(self, *a, **k):
        out = real(self, *a, **k)
        WALKS.append((name, self, {**dict(zip(fields, a)), **{n: v for n, v in k.items() if n != "end_state"}}, out))
        del WALKS[:-4000]
        return out
    setattr(TM.ThermalModel, name, walk)


NEAREST = []  # how far the walks with the plan's own rooms were from its store and hot water, K
CALLS, SCORED, FREE, SOLVED = [], [], [], []  # FREE: end heat is given no price while it holds anything
real_objectives = O.HeatPumpOptimizer._solve_objectives


def objectives(self, h):
    SCORED[:] = [(self, h)]
    return real_objectives(self, h)


CAP = []  # the user's limit for the store, while a plan is priced under it


def capped(real):
    """The tree's own price of end heat, with the store's end held to CAP: heat above the user's limit is heat he did not ask for."""
    def terminal(self, *a, **k):
        one, batch = real(self, *a, **k)

        def cost(room, slab, upper, lower, buffer=None):
            if CAP and buffer is not None and float(buffer[-1]) > CAP[0]:
                buffer = np.append(np.asarray(buffer, dtype=float)[:-1], CAP[0])
            return one(room, slab, upper, lower, buffer)
        return cost, batch
    return terminal


def score(opt, h, model, call, space, hot, heat, valve, walk):
    """TREE's objective for a plan: the bill, comfort at the product's own prices, starts, and what the end heat costs to make again."""
    h = dataclasses.replace(h, valve_targets=valve)
    objective = real_objectives(opt, h)[1]
    if hot is None:
        return float(objective(space))
    avail = O._stop_availability(opt, space, hot, float(model.params.max_electrical_power))
    flux = O.combi_dhw_net_series(model, walk[5], hot, call["dhw_draw_rates"], h.outdoor_temps, h.humidity, dt_hours=h.dt,
                                  level_kw=heat + hot) if model.params.dhw_store.combi else None
    return float(objective(space, hot, flux, avail))


if what in ("run", "next"):
    O.HeatPumpOptimizer._solve_objectives = objectives
if what in ("run", "next"):
    noted("simulate_trajectory", ("initial_state", "power_schedule", "weather"))
    noted("simulate_trajectory_with_dhw", ("initial_state", "space_power_schedule", "dhw_power_schedule", "weather"))


def published(r, hot):
    """The walk the plan was published with, and the space draw the house received in it. Every published temperature must be the walk's: a draw in
    the last steps can change the store and leave the rooms as they were, so the rooms alone name more than one walk. None where no walk is within 1e-4 K
    in every one, or where a temperature is published at another length: such a plan is refused and never scored."""
    tank = bool(len(hot))
    told = {0: r.room_temp_trajectory, 1: r.slab_temp_trajectory, 2: r.upper_temp_trajectory, 3: r.lower_temp_trajectory, 6: r.wood_temp_trajectory,
            **({4: r.dhw_temp_trajectory} if tank else {}), (5 if tank else 4): r.buffer_temp_trajectory}
    told = {i: np.asarray(v, dtype=float) for i, v in told.items() if v is not None and len(v)}
    must = {0} | ({4} if tank else set())
    if not must <= set(told):
        NEAREST.append(float("inf"))
        return None
    for name, model, call, out in reversed(WALKS):
        if (name == "simulate_trajectory_with_dhw") != tank or (tank and not np.allclose(call["dhw_power_schedule"], hot, atol=1e-9, rtol=0)):
            continue
        off = max(float("inf") if out[i] is None or len(out[i]) != len(v) else float(np.max(np.abs(np.asarray(out[i], dtype=float) - v))) for i, v in told.items())
        if off < 1e-4:
            return name, model, call
        NEAREST.append(off)
    return None


def within(space, hot, heat, top):
    """What one pump of ``top`` kW gives of a plan: hot water first in a step booked as hot water (project_space_against's rule), else the room first.
    Returns both draws, the room's heat in proportion, and the kWh planned over the maximum. Nobody pays for what is not delivered."""
    space, hot, heat = (np.asarray(x, dtype=float) for x in (space, hot, heat))
    over = np.maximum(space + hot - top, 0.0)
    if float(over.max(initial=0.0)) < 1e-6:
        return space, hot, heat, 0.0
    booked = hot > TM.MIN_RUNNING_DRAW_KW
    water = np.where(booked, np.minimum(hot, top), np.minimum(hot, np.maximum(top - space, 0.0)))
    room = np.where(over > 0, np.minimum(space, top - water), space)
    return room, water, heat * np.where(space > 0, room / np.where(space > 0, space, 1.0), 1.0), float(over.sum()) / 4


def delivered(d, steps):
    """The first ``steps`` of a plan as the pump can live them; the walk is one of the last solve's that begins as the plan does."""
    d = {**d, "beyond_lived": 0.0}
    if within(d["space"][:steps], d["hot"][:steps], d["space"][:steps], d["pump"])[3] == 0.0:
        return d
    for name, model, call, out in sorted(reversed(WALKS), key=lambda x: x[0] != "simulate_trajectory_with_dhw"):  # the walks that hold the hot water first
        tank = name == "simulate_trajectory_with_dhw"
        at = dict(zip(("room", "slab", "upper", "lower", *(("dhw", "buffer", "wood") if tank else ("buffer", "-", "wood"))), out))
        if not all(np.allclose(np.asarray(at[k], dtype=float)[:steps + 1], d[k][:steps + 1], atol=1e-5, rtol=0) for k in ENDKEYS if d[k] and at.get(k) is not None):
            continue
        if tank and not np.allclose(np.asarray(call["dhw_power_schedule"], dtype=float)[:steps], d["hot"][:steps], atol=1e-5, rtol=0):
            continue
        key = "space_power_schedule" if tank else "power_schedule"
        heat = np.array(call[key], dtype=float)
        room, water, heat[:steps], beyond = within(d["space"][:steps], d["hot"][:steps], heat[:steps], d["pump"])
        if not tank and not np.array_equal(water, np.asarray(d["hot"][:steps], dtype=float)):  # this walk cannot give less hot water
            continue
        now = {**call, key: heat}
        if tank:
            hot = np.array(call["dhw_power_schedule"], dtype=float)
            hot[:steps] = water
            now["dhw_power_schedule"] = hot
        out = getattr(model, name)(**now)
        at = dict(zip(("room", "slab", "upper", "lower", *(("dhw", "buffer", "wood") if tank else ("buffer", "-", "wood"))), out))
        d["space"], d["hot"], d["beyond_lived"] = [*map(float, room), *d["space"][steps:]], [*map(float, water), *d["hot"][steps:]], round(beyond, 4)
        if d["heat"]:
            d["heat"] = [*map(float, heat[:steps]), *d["heat"][steps:]]
        for k in ENDKEYS:
            if d[k] and at.get(k) is not None:
                d[k] = [round(float(v), 7) for v in at[k]]
        if d["combi"]:  # one store: the tap's temperature is the store's, whichever walk gave it
            d["dhw"] = list(d["buffer"])
        return d
    raise LookupError("a plan over the pump's maximum whose walk is not found")


def marks(params, start, n):
    """Per step, by the time it ends at: inside a hot-water use window (after its opening, to its close), and the steps that end at an opening."""
    inside, opening = [], []
    for i in range(n):
        at = start + timedelta(minutes=15 * (i + 1))
        spans = (getattr(params, "dhw_day_windows", None) or {}).get(at.weekday(), params.dhw_windows)
        hour = at.hour + at.minute / 60
        span = [((hour - a) % 24, (b - a) % 24 or 24.0) for a, b in spans or ()]
        inside.append(int(any(0 < into <= long for into, long in span) or not spans))
        if any(into == 0 for into, _ in span):
            opening.append(i)
    return {"inside": inside, "opening": opening}


def tap(d, model, call, store, spent):
    """The heat the taps got on a walk, kWh, by the model's own law (store_step: the nominal draw, scaled where the tap is under the mixed-use
    temperature), and what a kWh of it costs from this pump."""
    if "dhw_draw_rates" not in call or not d["dhw"]:
        return {"served": 0.0, "tap_price": 0.0, "kwh": 0.0, "cop": 1.0, "mean_price": 0.0}
    tank, draws = model.params.dhw_store, np.asarray(call["dhw_draw_rates"], dtype=float)
    got = sum(float(q) * TM.dhw_draw_scale(tank.tap_temp_for_store(float(t)), tank.inlet_c) for q, t in zip(draws, store)) / 4
    cop = model.compute_cop_dhw(float(np.mean(call["weather"].outdoor_temps)), max(d["need"] or [d["idle"] or 50.0]))
    air = float(np.mean(call["weather"].outdoor_temps))
    mean = float(np.mean([model.compute_cop_dhw(air, float(t)) for t in store[:-1:4]]))
    return {"kwh": round(float(np.sum(spent)) / 4, 4), "cop": round(mean, 4), "mean_price": float(np.mean(d["prices"])), "served": round(got, 4), "tap_price": round(float(np.mean(d["prices"])) / max(float(cop), 0.5), 5)}


ENDKEYS = ("room", "slab", "upper", "lower", "dhw", "buffer", "wood")


def chain(w, variant):
    """Days in a row: a plan of 24 h, its first 6 h lived through, the next from where they end. The plant is the tree's own."""
    params, cfg, state, px, *series = problem("extra", w)
    n, got, lived = len(px), None, w["add"]["days"] * 4
    ends = {"room": "room_temperature", "slab": "slab_temperature", "upper": "upper_floor_temperature", "lower": "lower_floor_temperature",
            "buffer": "buffer_tank_temperature", "wood": "wood_tank_temperature", "dhw": "dhw_temperature"}
    for k in range(lived):
        turn = lambda x: np.roll(x, -24 * k)
        d = solve("extra", w, variant, (params, cfg, state, turn(px), *map(turn, series)), START.replace(hour=6 * k % 24, day=15 + k // 4))
        if d["status"].startswith("failed"):
            return d
        d = delivered(d, 24)
        last = k == lived - 1
        for key in ("prices", "space", "hot", "need", "floor"):
            got_key = d[key][:24]
            d[key] = got_key if got is None else got[key] + got_key
        if d.get("inside"):
            mine = d["inside"][:24], [i + 24 * k for i in d["opening"] if i < 24]
            d["inside"], d["opening"] = mine if got is None else (got["inside"] + mine[0], got["opening"] + mine[1])
        for key, name in ends.items():
            now = d[key][:25] if last else d[key][:24]
            if d[key]:
                state = dataclasses.replace(state, **{name: d[key][24]})
            d[key] = now if got is None else got[key] + now
        state = dataclasses.replace(state, dhw_hours_since_legionella=20.0 + 6.0 * (k + 1), outdoor_temperature=float(np.roll(series[0], -24 * (k + 1))[0]))
        if got is not None:
            d["beyond"] = d["beyond_lived"] = round(d["beyond_lived"] + got["beyond_lived"], 4)
            d["cpu"], d["fuel"] = round(d["cpu"] + got["cpu"], 2), round(d["fuel"] / 4 + got["fuel"], 4)
        else:
            d["fuel"] = d["fuel"] / 4
        got = d
    return {**got, "chain": True, "heat": [], "refused": None}


def solve(kind, w, variant, given=None, start=START):
    if given is None and w and isinstance(w, dict) and w.get("add", {}).get("days"):
        return chain(w, variant)
    params, cfg, state, px, ot, wi, ra, so = given or problem(kind, w)
    n = len(px)
    asked = px * (1.0 + 1e-6 * (np.random.default_rng(variant).uniform(-1.0, 1.0, n) if variant else 0.0))
    o = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg)
    t = time.process_time()
    WALKS.clear()
    r = o.optimize(inputs=solve_inputs(initial_state=state, prices=asked, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=start,
                                       **(brought(w["add"].get("bring", ()), n) if kind == "extra" else {})))
    t = time.process_time() - t
    SOLVED[:] = [r]
    NEAREST.clear()
    space = np.asarray(r.power_schedule, dtype=float)
    hot = np.asarray(r.dhw_power_schedule, dtype=float) if len(r.dhw_power_schedule or ()) else np.zeros(n)
    two = bool(params.two_zone_enabled)
    shown = published(r, r.dhw_power_schedule or ())
    heat = None if shown is None else shown[2].get("space_power_schedule", shown[2].get("power_schedule"))
    if shown is not None and variant == int(os.environ.get("FROM", "0")) and given is None:
        CALLS.append((*shown, *SCORED[0]))
    keep = lambda x: [round(float(v), 7) for v in x] if x is not None and len(x) else []
    need = o._dhw_requirement
    floor = np.asarray(SCORED[0][1].temp_min_bounds, dtype=float)  # the product's own minimum in each step: lower outside the day hours
    if floor.shape != (n,):
        raise ValueError(f"one minimum per step wanted, got {floor.shape}")
    combi = bool(getattr(params, "combi_tank_active", False))
    mass = {"slab": params.slab_thermal_mass, "wood": params.wood_tank_thermal_mass if params.wood_tank_configured else 0.0,
            "buffer": params.buffer_tank_thermal_mass if len(r.buffer_temp_trajectory or ()) else 0.0,
            "dhw": params.dhw_tank_thermal_mass if params.dhw_enabled and not combi else 0.0,
            **({"upper": params.upper_floor_thermal_mass, "lower": params.lower_floor_thermal_mass} if two else {"room": params.room_thermal_mass})}
    pump = float(params.max_electrical_power)
    return {**({} if shown is not None else {"refused": f"no walk gives the published temperatures; the nearest is {min(NEAREST, default=float('nan')):.3f} K off"}), "pump": pump, "beyond": round(within(space, hot, space, pump)[3], 4), "cpu": round(t, 2), "status": str(r.status)[:60], "prices": keep(px), "space": keep(space), "hot": keep(hot), "heat": keep(heat), "valve": keep(r.valve_target_schedule), "min": cfg.min_temp, "floor": keep(floor), "max": cfg.max_temp,
            "room": keep(r.room_temp_trajectory), "upper": keep(r.upper_temp_trajectory) if two else [], "lower": keep(r.lower_temp_trajectory) if two else [],
            "slab": keep(r.slab_temp_trajectory), "buffer": keep(r.buffer_temp_trajectory), "wood": keep(r.wood_temp_trajectory), "dhw": keep(r.dhw_temp_trajectory),
            "top": float(min(params.dhw_max_temp, params.buffer_max_temp) if combi else params.buffer_max_temp), "hot_top": float(params.dhw_max_temp) if params.dhw_enabled else None, "combi": combi, "cycle": float(params.dhw_hard_max_temp) if combi and (state.dhw_hours_since_legionella or 0.0) > 300 else None, "need": keep(need), **(marks(params, start, n) if params.dhw_enabled else {}), "idle": float(getattr(params, "dhw_min_temp", 0.0)) if params.dhw_enabled else None, "mass": {k: round(float(v), 4) for k, v in mass.items()},
            "fuel": round(sum((r.fuel_cost or {}).values()) + float(r.source_fuel_cost or 0.0), 4), "bill": round(float(r.predicted_cost), 4),
            "deferred": round(float(r.deferred_energy_cost), 4), "obj": round(float(r.objective_value), 4), "miss": round(float(r.dhw_breach_cost), 2)}


if what == "rows":
    rows(rest[0])
    sys.exit()
if what == "extra":
    extra(ROWS_IN, rest[0])
    sys.exit()
warnings.simplefilter("ignore")
if what in ("play", "next"):
    import glob
    calls = {}
    for p in glob.glob(sys.argv[3]):
        with open(p, "rb") as f:
            while True:
                try:
                    row, call = pickle.load(f)  # written minutes ago by this script's own `run` in the same directory, never fetched
                except EOFError:
                    break
                calls[row] = call
    O.HeatPumpOptimizer._terminal_cost = capped(O.HeatPumpOptimizer._terminal_cost)
    emits = []  # beside each stop, the flow the emitters need then
    flows, stop = [], getattr(TM.ThermalParameters, "pump_heat_stop_c", None)
    if stop is not None:  # where the tree stops the pump's heat into the store in each step: the user's limit, or what emitters and tap need
        TM.ThermalParameters.pump_heat_stop_c = lambda self, flow_c: (emits.append(float(np.max(flow_c))), (lambda c: (flows.append(-273.0 if c is None else float(np.max(c))), c)[1])(stop(self, flow_c)))[1]

    def lived(plan, at):
        """``plan`` through ``at``, a published walk's model and arguments, as one pump can run it: (draws, heat, temperatures by name, stop temperatures)."""
        name, model, call = at
        call = {**call, "valve_targets": np.array(plan["valve"]) if plan["valve"] else None}
        space, water, heat, beyond = within(plan["space"], plan["hot"], plan["heat"], plan["pump"])
        tank = {"dhw_power_schedule": water} if "dhw_power_schedule" in call else {}
        heat = space if np.array_equal(space, heat) else heat
        flows.clear()
        emits.clear()
        out = getattr(model, name)(**{**call, ("space_power_schedule" if tank else "power_schedule"): heat, **tank})
        n = len(space)
        flow = [round(max(flows[i * len(flows) // n:(i + 1) * len(flows) // n]), 3) for i in range(n)] if flows and len(flows) % n == 0 else []
        walk = dict(zip((*KEYS, *(("dhw", "buffer", "wood") if tank else ("buffer", "-", "wood"))), out))
        return space, water, heat, beyond, call, tank, out, walk, flow

    if what == "next":  # the day after, by this tree: each plan lived through, the next day planned from where it ends and lived too, on rule.py's yardstick
        O.HeatPumpOptimizer._terminal_cost = (lambda real: lambda self, *a, **k: real(self, *a, **k) if not FREE else (lambda *x: 0.0, lambda *x: 0.0))(
            O.HeatPumpOptimizer._terminal_cost)
        listed = {tuple(k) for k in json.load(open(sys.argv[5]))}
        given = {(kind, name): w for kind, name, w in json.load(open(sys.argv[6]))}
        plans, by = {}, os.path.basename(sys.argv[3]).split(".")[0]
        kept = []  # every plan of the day after, as lived
        for p in sorted(glob.glob(sys.argv[4])):
            for d in map(json.loads, open(p)):
                if (d["set"], d["row"]) in listed and (d["set"], d["row"]) in calls:
                    plans.setdefault((d["set"], d["row"]), {}).setdefault(os.path.basename(p).split(".")[0], {})[d["variant"]] = d

        def days(key, side, variant, second):
            """One plan and the day after it: numbers and points of both days."""
            d = plans[key][side][variant]
            if d.get("error") or not d.get("heat"):
                raise LookupError(d.get("error") or d.get("refused") or "no walk kept")
            name, model, call, opt, h = calls[key]
            space, water, heat, beyond, now, tank, out, walk, flow = lived(d, (name, model, call))
            FREE.append(1)  # the first day's end heat is given no price: the day after uses it
            one = score(opt, h, model, now, space, tank.get("dhw_power_schedule"), heat, now["valve_targets"], out)
            FREE.clear()
            params, cfg, state, px, ot, *series = problem(key[0], given[key])
            ends = {"room_temperature": "room", "slab_temperature": "slab", "upper_floor_temperature": "upper", "lower_floor_temperature": "lower",
                    "buffer_tank_temperature": "buffer", "wood_tank_temperature": "wood", "dhw_temperature": "dhw"}
            end = {k: float(walk[v][-1]) for k, v in ends.items() if walk.get(v) is not None and len(walk[v])}
            for k in ("buffer_tank_temperature", *(("dhw_temperature",) if d["combi"] else ())):  # heat above the user's limit is not given to the day after
                if k in end:
                    end[k] = min(end[k], d["top"])
            store, goal, since = np.asarray(walk["dhw"], dtype=float) if tank else np.zeros(0), float(params.dhw_legionella_temp) - 0.5, (state.dhw_hours_since_legionella or 0.0) + len(px) / 4
            met = [i for i in range(2, len(store)) if store[i - 2:i + 1].min() >= goal]
            if met:  # a cycle that was held starts its clock again, one that was missed is still due
                since = (len(store) - 1 - met[-1]) / 4
            state = dataclasses.replace(state, dhw_hours_since_legionella=since, **end)
            after = solve(key[0], given[key], second, (params, cfg, state, px, ot, *series), START.replace(day=16))
            if after["status"].startswith("failed") or after.get("refused"):
                raise LookupError("the day after: " + (after.get("refused") or after["status"]))
            at = published(SOLVED[0], SOLVED[0].dhw_power_schedule or ())
            opt2, h2 = SCORED[0]
            space2, water2, heat2, beyond2, now2, tank2, out2, walk2, flow2 = lived(after, at)
            CAP.append(after["top"])
            two = score(opt2, h2, at[1], now2, space2, tank2.get("dhw_power_schedule"), heat2, now2["valve_targets"], out2)
            FREE.append(1)
            bare = score(opt2, h2, at[1], now2, space2, tank2.get("dhw_power_schedule"), heat2, now2["valve_targets"], out2)
            FREE.clear()
            CAP.clear()
            own = rule.unit(px) * rule.held(after, walk2)[0].get("dhw", 0.0)  # a separate tank's end heat, which the objective leaves out
            money = [float(((a + b) * px).sum()) / 4 + x["fuel"] for a, b, x in ((space, water, d), (space2, water2, after))]
            need = plans[key].get("main", {}).get(variant, d)["need"]
            when = {k: after.get(k) for k in ("inside", "opening")}
            kept.append({"row": " ".join(key), "by": by, "side": side, "pair": [variant, second], "starts_from": {k: round(v, 5) for k, v in end.items()}, "hours_since_cycle": since,
                         "paid": [round(float(v), 7) for v in space2 + water2], "plan": after, "lived": {k: [round(float(v), 5) for v in w] for k, w in walk2.items() if w is not None and len(w)}})
            stock = [rule.unit(np.array(x["prices"])) * sum(rule.held(x, w)[0].values()) for x, w in ((d, walk), (after, walk2))]
            return {"first": {"number": one, "money": money[0], "comfort": one - money[0], "end": 0.0, "beyond": beyond, "stock": stock[0], **tap(d, model, now, walk.get("dhw", ()), space + water), **rule.points(d, walk, need, when, flow)},
                    "after": {"number": two - own, "money": money[1], "comfort": bare - money[1], "end": two - bare - own, "beyond": beyond2, "stock": stock[1], **tap(after, at[1], now2, walk2.get("dhw", ()), space2 + water2),
                              **rule.points(after, walk2, after["need"], when, flow2)}, "total": one + two - own}

        with open(os.path.abspath(sys.argv[7]), "w") as f:
            k, of = map(int, (sys.argv[8] if len(sys.argv) > 8 else "0/1").split("/"))
            for key, sides in sorted(plans.items())[k::of]:
                got, wrong = {s: {} for s in sides}, []
                for pair in ((0, 0), (0, 1), (1, 0), (1, 1)):
                    for side in sides:
                        try:
                            got[side][pair] = days(key, side, *pair)
                        except Exception as err:  # noqa: BLE001 -- named, and the row gets no word from this tree
                            wrong.append(f"{side} {pair}: {type(err).__name__}: {err}"[:160])
                entry = {"row": " ".join(key), "by": by, "refused": wrong}
                if len(sides) == 2 and not wrong:
                    lay = lambda day, side: [got[side][p][day] for p in sorted(got[side])]
                    worse, alone = rule.hard(lay("after", "main"), lay("after", "head"), True)
                    if alone:  # one price alone: two more
                        for pair in ((0, 2), (0, 3)):
                            for side in sides:
                                try:
                                    got[side][pair] = days(key, side, *pair)
                                except Exception as err:  # noqa: BLE001
                                    wrong.append(f"{side} {pair}: {type(err).__name__}: {err}"[:160])
                        worse, still = rule.hard(lay("after", "main"), lay("after", "head"), True)
                        entry["alone"] = [k for k in alone if k not in worse]
                        entry["alone"] += [k for k in still if k not in entry["alone"]]
                    a, b = ([got[s][p]["total"] for p in sorted(got[s])] for s in ("main", "head"))
                    mid = lambda side, day, k: float(np.median([x[k] for x in lay(day, side)]))
                    tol = max(0.02, 0.001 * abs(mid("main", "first", "money") + mid("main", "after", "money")))
                    entry["over"] = [round(got[by][p]["after"]["over"], 3) for p in ((0, 0), (0, 1), (1, 0), (1, 1))]  # this tree's own day after, from its own first day
                    entry |= {"word": rule.word(a, b, tol), "word_after": rule.word(*([x["number"] for x in lay("after", s)] for s in ("main", "head")), tol), "hard": worse, "gap": round(float(np.median(b) - np.median(a)), 3), "spread": round(max(max(a) - min(a), max(b) - min(b)), 3), "pairs": len(a),
                              **{f"{k}_{day}": f(lay(day, "main"), lay(day, "head")) for day in ("first", "after") for k, f in (("excused", rule.excused), ("tenth", rule.tenth))},
                              "price": rule.water_price(lay("first", "main"), lay("first", "head"), lay("after", "main"), lay("after", "head")),
                              "made_of": {day: {k: [round(mid(s, day, k), 3) for s in ("main", "head")] for k in ("number", "money", "comfort", "end", "hot", "cold", "water", "window", "opening", "over", "over_user", "beyond", "low", "served")}
                                          for day in ("first", "after")}}
                print(json.dumps(entry), file=f, flush=True)
                if entry.get("word"):
                    print(f"  {entry['row']}: by {by}: {entry['word']}{', HARD IN THE DAY AFTER: ' + '; '.join(rule.SAYS[k] for k in worse) if worse else ''}: {entry['gap']:+.3f} over the plan and the day after "
                          f"(noise {entry['spread']:.3f}, {entry['pairs']} pairs)" + (f"; in one price alone: {', '.join(entry['alone'])}" if entry.get("alone") else ""))
                    for which in ("first", "after"):
                        print(f"      {which:5s} main -> head: " + ", ".join(f"{k} {x[0]:.2f} -> {x[1]:.2f}" for k, x in entry["made_of"][which].items() if k in ("money", "comfort", "end") or max(x) > 0.005))
                else:
                    print(f"  {entry['row']}: by {by}: NO WORD: {'; '.join(wrong) or 'one side only'}")
        with open(os.path.abspath(sys.argv[7]) + ".plans", "w") as f:
            f.writelines(json.dumps(x, default=lambda v: np.asarray(v).tolist()) + "\n" for x in kept)
        sys.exit()
    with open(os.path.abspath(sys.argv[5]), "w") as f:
        for p in glob.glob(sys.argv[4]):
            for line in open(p):
                d = json.loads(line)
                if "error" in d or (d["set"], d["row"]) not in calls or not d["heat"]:
                    continue
                name, model, call, opt, h = calls[(d["set"], d["row"])]
                try:
                    space, water, heat, beyond, call, hot, out, _, flow = lived(d, (name, model, call))
                    raw = score(opt, h, model, call, space, hot.get("dhw_power_schedule"), heat, call["valve_targets"], out)
                    CAP.append(d["top"])
                    priced = score(opt, h, model, call, space, hot.get("dhw_power_schedule"), heat, call["valve_targets"], out)
                    CAP.clear()
                except Exception as err:  # noqa: BLE001
                    print(json.dumps({"set": d["set"], "row": d["row"], "variant": d["variant"], "plan": os.path.basename(p).split(".")[0], "error": str(err)[:200]}), file=f)
                    continue
                n = len(space)
                emit = [round(max(emits[i * len(emits) // n:(i + 1) * len(emits) // n]), 3) for i in range(n)] if emits and len(emits) % n == 0 else []
                got = {"emit": emit, **({"paid": [round(float(v), 7) for v in space + water]} if beyond > 0.0 else {}), "score": round(priced, 5), "raw": round(raw, 5), "flow": flow, **{k: [round(float(v), 5) for v in out[i]] if out[i] is not None else [] for i, k in enumerate(KEYS)}}
                got["buffer"] = [round(float(v), 5) for v in out[5 if hot else 4]]
                got |= tap(d, model, call, out[4] if hot else (), space + water)
                got["dhw"] = [round(float(v), 5) for v in out[4]] if hot else []
                got["wood"] = [round(float(v), 5) for v in out[6]] if out[6] is not None else []
                print(json.dumps({"set": d["set"], "row": d["row"], "variant": d["variant"], "plan": os.path.basename(p).split(".")[0], **got}), file=f)
    sys.exit()
k, of = map(int, sys.argv[5].split("/"))
only = sys.argv[6].split(",") if len(sys.argv) > 6 else None
with open(rest[1], "a") as f, open(rest[1] + ".calls", "ab") as g:
    for j, (kind, name, w) in enumerate(json.load(open(rest[0]))):
        if j % of != k or (only and kind not in only and f"{kind} {name}" not in only):
            continue
        CALLS.clear()
        once = os.environ.get("ONCE")  # a list of rows whose plans are kept: one solve each, to check them
        for variant in range(int(os.environ.get("FROM", "0")), 1 if once and [kind, name] in json.load(open(once)) else int(os.environ.get("VARIANTS", "4"))):
            try:
                d = solve(kind, w, variant)
            except Exception as err:  # noqa: BLE001 - a row a tree refuses is an answer
                d = {"error": f"{type(err).__name__}: {err}"[:200]}
            print(json.dumps({"set": kind, "row": name, "variant": variant, **d}), file=f, flush=True)
        if CALLS:
            pickle.dump(((kind, name), CALLS[0]), g)
