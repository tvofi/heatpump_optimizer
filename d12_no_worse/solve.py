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
import pickle
rest = [os.path.abspath(p) for p in sys.argv[3:5]]
ROWS_IN = os.path.abspath(tree)
os.chdir(tree if os.path.isdir(tree) else ".")  # `extra` is given a file and runs in a tree
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import dataclasses
import warnings
from datetime import datetime

import numpy as np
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
            got.append(["extra", f"{home}, {day_name}", {"config": installs[home], "price": price, "climate": climate, "add": add}])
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
        params = TM.ThermalParameters.from_config({"mixing_valve_mode": "manual", "dhw_enabled": True, "dhw_combi_tank_enabled": True, "buffer_tank_volume": volume, "buffer_max_temperature": 70.0,
                                                  "house_heat_loss_coefficient": loss, **({"heat_pump_max_outlet_temp": outlet} if outlet else {})})
        cfg = O.OptimizationConfig(horizon_hours=hours, time_step_minutes=15, target_temp=21.0, min_temp=20.7, max_temp=ceiling)
        return params, cfg, cell_state(50.0, None), day(prices, n), np.full(n, out), np.zeros(n), np.zeros(n), np.zeros(n)
    c = w["config"]
    add = w.get("add", {})
    params = dataclasses.replace(TM.ThermalParameters.from_config(c), **add.get("params", {}))
    cfg = dataclasses.replace(O.OptimizationConfig.from_mapping(c), horizon_hours=24, time_step_minutes=15, **add.get("cfg", {}))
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
SPLIT = {}  # a row's days after, by side: what each number is made of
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
    the last steps can change the store and leave the rooms as they were, so the rooms alone name more than one walk. None where no walk is within 1e-4 K:
    such a plan is refused and never scored."""
    want = np.asarray(r.room_temp_trajectory, dtype=float)
    tank = bool(len(hot))
    told = {0: r.room_temp_trajectory, 1: r.slab_temp_trajectory, **({4: r.dhw_temp_trajectory} if tank else {}), (5 if tank else 4): r.buffer_temp_trajectory}
    for name, model, call, out in reversed(WALKS):
        if (name == "simulate_trajectory_with_dhw") == tank and len(out[0]) == len(want) and np.allclose(out[0], want, atol=1e-9, rtol=0):
            if not tank or np.allclose(call["dhw_power_schedule"], hot, atol=1e-9, rtol=0):
                off = max((float(np.max(np.abs(np.asarray(out[i], dtype=float) - np.asarray(v, dtype=float)))) for i, v in told.items()
                           if out[i] is not None and v is not None and len(v) == len(out[i])), default=0.0)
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
    for name, model, call, out in reversed(WALKS):
        tank = name == "simulate_trajectory_with_dhw"
        at = dict(zip(("room", "slab", "upper", "lower", *(("dhw", "buffer", "wood") if tank else ("buffer", "-", "wood"))), out))
        if not all(np.allclose(np.asarray(at[k], dtype=float)[:steps + 1], d[k][:steps + 1], atol=1e-5, rtol=0) for k in ENDKEYS if d[k] and at.get(k) is not None):
            continue
        if tank and not np.allclose(np.asarray(call["dhw_power_schedule"], dtype=float)[:steps], d["hot"][:steps], atol=1e-5, rtol=0):
            continue
        key = "space_power_schedule" if tank else "power_schedule"
        heat = np.array(call[key], dtype=float)
        room, water, heat[:steps], beyond = within(d["space"][:steps], d["hot"][:steps], heat[:steps], d["pump"])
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
        return d
    raise LookupError("a plan over the pump's maximum whose walk is not found")


def parts(d, walk, drawn, number, end=0.0):
    """What a day's number is made of: money; heat left (its price); the rest, which is comfort in the rooms and starts. Beside it, K*h over and under the
    rooms' limits and of missing hot water, which no number holds."""
    px, tank = np.array(d["prices"]), np.asarray(walk["dhw"], dtype=float) if d["dhw"] else np.zeros(0)
    air = [np.asarray(walk[k], dtype=float)[1:] for k in ("upper", "lower") if d[k]] or [np.asarray(walk["room"], dtype=float)[1:]]
    money = float((drawn * px).sum()) / 4 + d["fuel"]
    m = min(len(d["need"] or ()), max(len(tank) - 1, 0))
    k_h = lambda x: round(float(np.maximum(x, 0).sum()) / 4, 2)
    return {"money": round(money, 2), "end": round(end, 2), "comfort": round(number - money - end, 2), "warm_kh": k_h(np.max(air, axis=0) - d["max"]),
            "cold_kh": k_h(d["min"] - np.min(air, axis=0)), "water_kh": k_h(np.array(d["need"][:m]) - tank[1:m + 1]) if m else 0.0}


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
        for key in ("prices", "space", "hot", "need"):
            got_key = d[key][:24]
            d[key] = got_key if got is None else got[key] + got_key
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
    if shown is not None and not variant and given is None:
        CALLS.append((*shown, *SCORED[0]))
    keep = lambda x: [round(float(v), 7) for v in x] if x is not None and len(x) else []
    need = o._dhw_requirement
    combi = bool(getattr(params, "combi_tank_active", False))
    mass = {"slab": params.slab_thermal_mass, "wood": params.wood_tank_thermal_mass if params.wood_tank_configured else 0.0,
            "buffer": params.buffer_tank_thermal_mass if len(r.buffer_temp_trajectory or ()) else 0.0,
            "dhw": params.dhw_tank_thermal_mass if params.dhw_enabled and not combi else 0.0,
            **({"upper": params.upper_floor_thermal_mass, "lower": params.lower_floor_thermal_mass} if two else {"room": params.room_thermal_mass})}
    pump = float(params.max_electrical_power)
    return {**({} if shown is not None else {"refused": f"no walk gives the published temperatures; the nearest with the same rooms is {min(NEAREST, default=float('nan')):.3f} K off"}), "pump": pump, "beyond": round(within(space, hot, space, pump)[3], 4), "cpu": round(t, 2), "status": str(r.status)[:60], "prices": keep(px), "space": keep(space), "hot": keep(hot), "heat": keep(heat), "valve": keep(r.valve_target_schedule), "min": cfg.min_temp, "max": cfg.max_temp,
            "room": keep(r.room_temp_trajectory), "upper": keep(r.upper_temp_trajectory) if two else [], "lower": keep(r.lower_temp_trajectory) if two else [],
            "slab": keep(r.slab_temp_trajectory), "buffer": keep(r.buffer_temp_trajectory), "wood": keep(r.wood_temp_trajectory), "dhw": keep(r.dhw_temp_trajectory),
            "top": float(min(params.dhw_max_temp, params.buffer_max_temp) if combi else params.buffer_max_temp), "hot_top": float(params.dhw_max_temp) if params.dhw_enabled else None, "combi": combi, "cycle": float(params.dhw_hard_max_temp) if combi and (state.dhw_hours_since_legionella or 0.0) > 300 else None, "need": keep(need), "idle": float(getattr(params, "dhw_min_temp", 0.0)) if params.dhw_enabled else None, "mass": {k: round(float(v), 4) for k, v in mass.items()},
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
    if what == "next":
        listed = {tuple(k) for k in json.load(open(sys.argv[5]))}
        given = {(kind, name): w for kind, name, w in json.load(open(sys.argv[6]))}
        paid, known, book = {}, {}, os.environ.get("AFTER")  # AFTER: a file of days after already paid for on this plant; new ones are added to it
        if book and os.path.exists(book):
            for e in map(json.loads, open(book)):
                if not e.get("split"):
                    continue
                known.setdefault((e["set"], e["row"], e["side"], e["variant"]), []).append(tuple(e["paid"]))
                if e.get("split"):
                    SPLIT.setdefault((e["set"], e["row"]), {}).setdefault(e["side"], []).append(e["split"])
        O.HeatPumpOptimizer._terminal_cost = (lambda real: lambda self, *a, **k: real(self, *a, **k) if not FREE else (lambda *x: 0.0, lambda *x: 0.0))(
            O.HeatPumpOptimizer._terminal_cost)
        for p in sorted(glob.glob(sys.argv[4])):
            for line in open(p):
                d = json.loads(line)
                key = d["set"], d["row"]
                side = os.path.basename(p).split(".")[0]
                if key in listed and (*key, side, d.get("variant")) in known:
                    paid.setdefault(key, {}).setdefault(side, []).extend(known[(*key, side, d["variant"])])
                    continue
                if key not in listed or key not in calls or d["variant"] > 1 or not d.get("heat"):
                    continue
                name, model, call, opt, h = calls[key]
                call = {**call, "valve_targets": np.array(d["valve"]) if d["valve"] else None}
                space, water, heat, _ = within(d["space"], d["hot"], d["heat"], d["pump"])
                hot = {"dhw_power_schedule": water} if "dhw_power_schedule" in call else {}
                heat = space if np.array_equal(space, heat) else heat
                out = getattr(model, name)(**{**call, ("space_power_schedule" if hot else "power_schedule"): heat, **hot})
                FREE.append(1)
                first = score(opt, h, model, call, space, hot.get("dhw_power_schedule"), heat, call["valve_targets"], out)
                FREE.clear()
                params, cfg, state, px, ot, *series = problem(key[0], given[key])
                ends = dict(zip(("room_temperature", "slab_temperature", "upper_floor_temperature", "lower_floor_temperature"), out))
                ends["buffer_tank_temperature"] = out[5 if hot else 4]
                ends["wood_tank_temperature"] = out[6]
                if hot:
                    ends["dhw_temperature"] = out[4]
                for k in ("buffer_tank_temperature", *(("dhw_temperature",) if d["combi"] else ())):  # nor is it given to the day after
                    if ends.get(k) is not None and len(ends[k]):
                        ends[k] = np.minimum(ends[k], d["top"])
                state = dataclasses.replace(state, dhw_hours_since_legionella=20.0 + len(px) / 4, **{k: float(v[-1]) for k, v in ends.items() if v is not None and len(v)})
                planned = d["variant"]
                one = parts(d, dict(zip(("room", "slab", "upper", "lower", "dhw"), out)) if hot else {**dict(zip(("room", "slab", "upper", "lower"), out)), "dhw": []}, space + water, first)
                for variant in (0, 1):
                    after = solve(key[0], given[key], variant, (params, cfg, state, px, ot, *series), START.replace(day=16))
                    room, water, warm, beyond = within(after["space"], after["hot"], after["heat"] or after["space"], after["pump"])
                    lived2 = None
                    if beyond > 0.0:  # the day after is lived by the same pump: its objective moves by what the cut plan is worth less
                        shown = published(SOLVED[0], SOLVED[0].dhw_power_schedule or ())
                        if shown is None:
                            print(f"  {' '.join(key)}: the day after plans {beyond:.2f} kWh over the pump's maximum and its walk is not found: NOT COUNTED")
                            continue
                        name2, model2, call2 = shown
                        opt2, h2 = SCORED[0]
                        call2 = {**call2, "valve_targets": np.array(after["valve"]) if after["valve"] else None}
                        worth = []
                        for a, b, c in ((np.array(after["space"]), np.array(after["hot"]), np.array(after["heat"])), (room, water, warm)):
                            c = a if np.array_equal(a, c) else c
                            tank = {"dhw_power_schedule": b} if "dhw_power_schedule" in call2 else {}
                            out2 = getattr(model2, name2)(**{**call2, ("space_power_schedule" if tank else "power_schedule"): c, **tank})
                            lived2 = dict(zip(("room", "slab", "upper", "lower", "dhw"), out2)) if tank else None
                            worth.append(score(opt2, h2, model2, call2, a, tank.get("dhw_power_schedule"), c, call2["valve_targets"], out2))
                        after["obj"] = round(after["obj"] + worth[1] - worth[0], 4)
                        after["bill"] = round(after["bill"] - float(((np.array(after["space"]) + after["hot"] - room - water) * np.array(after["prices"])).sum()) / 4, 4)
                    entry = (round(first, 3), after["obj"], after["bill"], after["starts"] if "starts" in after else None)
                    paid.setdefault(key, {}).setdefault(side, []).append(entry)
                    two = parts(after, lived2 or after, room + water, after["obj"], after["deferred"])
                    SPLIT.setdefault(key, {}).setdefault(side, []).append((one, two))
                    if book:
                        with open(book, "a") as f:
                            print(json.dumps({"set": key[0], "row": key[1], "side": side, "variant": planned, "second": variant, "paid": entry, "split": [one, two], "over_the_pump_kwh": round(beyond, 3),
                                              "plan": {k: after[k] for k in ("space", "hot", "heat", "valve")}}), file=f, flush=True)
        for key, sides in sorted(paid.items()):
            total = {k: [a + b for a, b, *_ in v] for k, v in sides.items()}
            if len(total) == 1:
                print(f"  {' '.join(key)}: {list(total)[0]} alone over the plan and the day after: {min(total[list(total)[0]]):.3f} to {max(total[list(total)[0]]):.3f}")
            if len(total) == 2:
                gap = float(np.median(total["head"]) - np.median(total["main"]))
                spread = max(max(v) - min(v) for v in total.values())
                print(f"  {' '.join(key)}: {'WORSE' if min(total['head']) > max(total['main']) + 0.02 else 'better' if max(total['head']) < min(total['main']) - 0.02 else 'equal'}: "
                      f"{gap:+.3f} over the plan and the day after (noise {spread:.3f}); plan and day after, main {sides['main'][0][:3]}, head {sides['head'][0][:3]}")
                both = SPLIT.get(key, {})
                if len(both) == 2:
                    mid = lambda side, day, k: float(np.median([x[day][k] for x in both[side]]))
                    print("      made of, main -> head: " + "; ".join(f"{('first day', 'day after')[day]} " + ", ".join(
                        f"{k} {mid('main', day, k):.2f} -> {mid('head', day, k):.2f}" for k in ("money", "comfort", "end", "warm_kh", "cold_kh", "water_kh")) for day in (0, 1)))
        sys.exit()
    O.HeatPumpOptimizer._terminal_cost = capped(O.HeatPumpOptimizer._terminal_cost)
    flows, stop = [], getattr(TM.ThermalParameters, "pump_heat_stop_c", None)
    if stop is not None:  # where the tree stops the pump's heat into the store in each step: the user's limit, or what emitters and tap need
        TM.ThermalParameters.pump_heat_stop_c = lambda self, flow_c: (lambda c: (flows.append(-273.0 if c is None else float(np.max(c))), c)[1])(stop(self, flow_c))
    with open(os.path.abspath(sys.argv[5]), "w") as f:
        for p in glob.glob(sys.argv[4]):
            for line in open(p):
                d = json.loads(line)
                if "error" in d or (d["set"], d["row"]) not in calls or not d["heat"]:
                    continue
                name, model, call, opt, h = calls[(d["set"], d["row"])]
                call = {**call, "valve_targets": np.array(d["valve"]) if d["valve"] else None}
                space, water, heat, beyond = within(d["space"], d["hot"], d["heat"], d["pump"])
                hot = {"dhw_power_schedule": water} if "dhw_power_schedule" in call else {}
                heat = space if np.array_equal(space, heat) else heat
                flows.clear()
                try:
                    out = getattr(model, name)(**{**call, ("space_power_schedule" if hot else "power_schedule"): heat, **hot})
                    n = len(space)
                    flow = [round(max(flows[i * len(flows) // n:(i + 1) * len(flows) // n]), 3) for i in range(n)] if flows and len(flows) % n == 0 else []
                    raw = score(opt, h, model, call, space, hot.get("dhw_power_schedule"), heat, call["valve_targets"], out)
                    CAP.append(d["top"])
                    priced = score(opt, h, model, call, space, hot.get("dhw_power_schedule"), heat, call["valve_targets"], out)
                    CAP.clear()
                except Exception as err:  # noqa: BLE001
                    print(json.dumps({"set": d["set"], "row": d["row"], "variant": d["variant"], "plan": os.path.basename(p).split(".")[0], "error": str(err)[:200]}), file=f)
                    continue
                got = {**({"paid": [round(float(v), 7) for v in space + water]} if beyond > 0.0 else {}), "score": round(priced, 5), "raw": round(raw, 5), "flow": flow, **{k: [round(float(v), 5) for v in out[i]] if out[i] is not None else [] for i, k in enumerate(KEYS)}}
                got["buffer"] = [round(float(v), 5) for v in out[5 if hot else 4]]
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
        for variant in range(1 if once and [kind, name] in json.load(open(once)) else int(os.environ.get("VARIANTS", "4"))):
            try:
                d = solve(kind, w, variant)
            except Exception as err:  # noqa: BLE001 - a row a tree refuses is an answer
                d = {"error": f"{type(err).__name__}: {err}"[:200]}
            print(json.dumps({"set": kind, "row": name, "variant": variant, **d}), file=f, flush=True)
        if CALLS:
            pickle.dump(((kind, name), CALLS[0]), g)
