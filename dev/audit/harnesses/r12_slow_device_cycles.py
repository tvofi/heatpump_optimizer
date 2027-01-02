#!/usr/bin/env python3
"""A shortened plan against the pump running alone, solved again every half hour, in a plant that is not the model.

CLAIM. In every house `work.refusal` admits, a day of plans at the minimum budget is no worse than the pump on its own
thermostats, by one number: the bill, plus the product's own comfort terms, less the end heat at what it costs to
make again. Hot water stands beside it: a missed degree is never bought with money.
METRIC. Per row, that number for each arm; a row is worse when it rises by more than 0.02 or 0.1 % of the bill.
PERTURBATION. `--refusal off` plays the refused houses too: the row "two tank + tanks 3000/3000/1500 L, pins" must then come out worse.

The plant is class Plant of proto/loop.py, the rows are d12_no_worse/{rows,extra}.json and proto/crossed.json, and all are read
from the commits below with `git show` (fetch them by SHA first), so none is copied here. Not one line of ThermalModel is in the plant.

    python3 dev/audit/harnesses/r12_slow_device_cycles.py play SET OUT K/N ARMS [--hours 0.5] [--only NAME|NAME] [--refusal off] [--every N]
    python3 dev/audit/harnesses/r12_slow_device_cycles.py tally ARM FILE...
    python3 dev/audit/harnesses/r12_slow_device_cycles.py pace
    python3 dev/audit/harnesses/r12_slow_device_cycles.py --self-test

SET: rows, extra, crossed, groups, caps (own-tank houses under a power cap flat over the day, 0.05 kW over, 1.5, 2 and 3 times the
pump's lowest level), silent (half power from 22 to 06) or fast (four rows at 0.15 to 1.0 kW/K, each with a floor of 17, 19 and 20 C). ARMS, comma separated: none (a full solve), a number (that budget
in every cycle), alone (no plan), kill (the second solve never comes), once (it comes at half the need), none@V (prices off
by a millionth, draw V: the null). COLD=2 in the environment makes the real day 2 K colder than every forecast; SEED another house.

EXPECTED RESULT refused_weeks_moved=0 at `pace` (no plant: a week of solves on ten computers under the shipped rule).
EXPECTED RESULT worse=1 at `tally 18750` over rows and extra: matrix row 36, whose 50 L tank misses one quarter by 0.07 K more than the
pump alone, inside the null's own spread. worse=0 over crossed, groups, caps and silent, and over rows with COLD=2.
EXPECTED RESULT worse=2 at `tally 18750` over fast with COLD=2: row 21 at 0.3 kW/K, and row 72 with a floor of 20 C.
"""
import argparse
import collections
import dataclasses
import json
import os
import subprocess
import sys
import time
import warnings
from datetime import timedelta
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")
import numpy as np  # noqa: E402

TREE = Path(__file__).resolve().parents[3]
PLANT, ROWS, CROSS = "853350e6f2b362047bb14d9a3379c612daa2a6e6", "48ec9c6198f483ed0fcbad87caa7f5d9d6e9d1f5", "93784b8e92e6c89849fc6802a192e221629a4f0e"
SEED, COLD = int(os.environ.get("SEED", 1)), float(os.environ.get("COLD", 0))


def shown(sha, path):
    return subprocess.run(["git", "show", f"{sha}:{path}"], cwd=TREE, check=True, capture_output=True, text=True).stdout


def readable(w):
    """The row as written, or an error: extra.json wraps the install once more, and a config nobody can read plays the default house."""
    c = w["config"]
    if "config" in c:
        c = c["config"]
    if "config" in c or not {"heat_pump_max_power", "target_temperature"} <= set(c):
        raise SystemExit(f"a config this harness cannot read: {sorted(c)[:6]}")
    # The house is what the product is told: a window area nobody entered is the product's own, in the plant too.
    from heatpump_optimizer.const import CONF_WINDOW_AREA, DEFAULT_WINDOW_AREA
    return {**w, "config": {CONF_WINDOW_AREA: DEFAULT_WINDOW_AREA, **c}}


def load_plant():
    """The rows' solve inputs and the plant, in this module's names: each household draws at its own hours and a mixing
    return is taken from the stores by what each holds."""
    os.chdir(TREE)
    argv, sys.argv = sys.argv, ["x", "none", str(TREE)]
    exec(shown(ROWS, "d12_no_worse/solve.py").split("#: The walks made since")[0], globals())
    code = shown(PLANT, "proto/loop.py").split('if __name__ == "__main__"')[0].split('"""', 2)[2]
    for old, new in (
            ("draw = 2.2 if (6 <= hour < 8.5 or 17 <= hour < 19) and s.has_dhw else 0.0", "draw = s.draw[int(hour * 4) % 96]"),
            ("for x, c in zip(s.S, s.c): x[1] -= tot / len(s.S) * dt / c",
             "ex = [max(0.0, x[1] - min(zone)) for x in s.S]; [x.__setitem__(1, x[1] - tot * e / max(sum(ex), 1e-9) * dt / c) for x, c, e in zip(s.S, s.c, ex)]")):
        if code.count(old) != 1:
            raise SystemExit("the plant is not the one this harness repairs")
        code = code.replace(old, new)
    exec(code, globals())
    exec(HOUSES, globals())
    sys.argv = argv


def given(p, w, n):
    """What the row brings into the solve beside its config: pins, Off steps, sun, and this harness's own power caps."""
    more = brought(w.get("add", {}).get("bring", ()), n) if w.get("add") else {}
    if (cap := w.get("cap")) is not None:
        kind, amount = cap
        hour = np.arange(n) / 4 % 24
        level = max(float(p.min_electrical_power), 0.15)
        full = float(p.max_electrical_power)
        more["power_caps_extra"] = (np.where((hour >= 22) | (hour < 6), amount * full, full) if kind == "silent"
                                    else np.full(n, level + 0.05 if amount == "edge" else level * amount))
    return more


def with_house(kind, w, loss, floor):
    """The row in a house of another loss, kW/K, and comfort floor."""
    p = problem(kind, w)[0]
    c, scale = dict(w["config"]), loss / p.house_heat_loss_base
    fields = {"upper_floor_heat_loss": p.upper_floor_heat_loss, "lower_floor_heat_loss": p.lower_floor_heat_loss} if p.two_zone_enabled else {
        "house_heat_loss_coefficient": p.heat_loss_coefficient}
    return {**w, "config": {**c, **{k: v * scale for k, v in fields.items()}, "min_temperature": floor}}


def rows_of(name):
    if name == "groups":
        return group_rows()
    if name == "fast":
        return [[a, f"{b}, {loss} kW/K, floor {floor}", with_house(a, w, loss, floor)] for a, b, w in rows_of("rows") + rows_of("extra")
                if b in ("row 21", "row 52", "row 72") or b.startswith("12 ") for loss in (0.15, 0.3, 0.5, 0.7, 0.85, 1.0) for floor in (17.0, 19.0, 20.0)]
    if name in ("caps", "silent"):
        own = [r for r in rows_of("rows") + rows_of("extra") if not r[2].get("add", {}).get("bring") and r[2]["climate"] == "winter_cold"
               and (q := problem(r[0], r[2])[0]).dhw_enabled and not q.one_store]
        kinds = (("flat", "edge"), ("flat", 1.5), ("flat", 2.0), ("flat", 3.0)) if name == "caps" else (("silent", 0.5),)
        return [[name, f"{a} {b}, cap {k[0]} {k[1]}", {**w, "cap": k}] for a, b, w in own for k in kinds]
    text = shown(CROSS, "proto/crossed.json") if name == "crossed" else shown(ROWS, f"d12_no_worse/{name}.json")
    return [[a, b, readable(w)] for a, b, w in json.loads(text) if isinstance(w, dict)]    # the bare tables are combi stores: refused


def reason(kind, w):
    """What the shipped rule says of this row."""
    from heatpump_optimizer import work
    p, cfg, st, px, ot, wi, ra, so = problem(kind, w)
    return work.refusal(p, cfg, solve_inputs(initial_state=st, prices=px, outdoor_temps=ot, wind_speeds=wi, precipitation=ra,
                                             solar_radiation=so, start_time=START, **given(p, w, len(px))), HOURS * 60)


def verdict(plan, alone):
    """better, same or worse, by the one number; hot water shorter than the pump's own is worse whatever it saves."""
    noise = max(0.02, 1e-3 * abs(alone["bill"]))
    change = plan["number"] - alone["number"]
    if change > noise or plan["short"] > alone["short"] + 0.05 or plan["water"] > alone["water"] + 0.05:
        return "worse"
    return "better" if change < -noise else "same"


def tally(arm, files):
    played = collections.defaultdict(dict)
    for path in files:
        for line in open(path):
            r = json.loads(line)
            played[r["set"], r["row"], r["climate"], r["price"]][r["arm"]] = r
    count, moved, sums = collections.Counter(), [], collections.Counter()
    for key, arms in sorted(played.items()):
        if arm not in arms or "alone" not in arms or "number" not in arms[arm] or "number" not in arms["alone"]:
            count["unread"] += 1
            print("UNREAD", *key, {a: v.get("error") or v.get("skip") for a, v in arms.items()})
            continue
        got = verdict(arms[arm], arms["alone"])
        count[got] += 1
        moved.append(arms[arm]["number"] - arms["alone"]["number"])
        for side, v in (("plan", arms[arm]), ("alone", arms["alone"])):
            for field in ("bill", "starts", "under", "over", "short", "water"):
                sums[side, field] += v[field]
        if got == "worse":
            print("WORSE", *key, *(f"{f} {arms[arm][f]} against {arms['alone'][f]};" for f in ("number", "bill", "short", "water", "under", "over")))
    for field in ("bill", "starts", "under", "over", "short", "water"):
        print(f"  {field:7s} alone {sums['alone', field]:10.2f}   plan {sums['plan', field]:10.2f}")
    print(f"RESULT rows={len(moved)} better={count['better']} same={count['same']} worse={count['worse']} unread={count['unread']} "
          f"median={np.median(moved) if moved else float('nan'):.2f}")
    return count


def self_test():
    """The reader stops on a config wrapped twice, and the verdict sees each way a plan can lose."""
    try:
        readable({"config": {"config": {"config": {}}}})
        stops = False
    except SystemExit:
        stops = True
    day = dict(number=10.0, bill=10.0, short=0.0, water=0.0)
    seen = [verdict({**day, **x}, day) for x in ({}, {"number": 9.0}, {"number": 10.5}, {"number": 5.0, "short": 1.0}, {"number": 5.0, "water": 1.0})]
    ok = stops and seen == ["same", "better", "worse", "worse", "worse"]
    print(f"RESULT self_test={'ok' if ok else 'FAILED'}")
    return 0 if ok else 1


#: Computers by the seconds a full solve takes, its spread between runs, whether one ever finished, and solves a loaded computer makes three times slower.
COMPUTERS = (
    ("300 s", 300, 1.36, True, ()), ("700 s, killed once", 700, 1.2, True, (5,)), ("1300 s, killed once", 1300, 1.2, True, (5,)),
    *((f"{x} s, spread 1.36", x, 1.36, True, ()) for x in (1500, 1700, 1800, 2000)),
    ("2600 s, never measured", 2600, 1.2, False, ()), ("5000 s, never measured", 5000, 1.2, False, ()), ("20000 s, never measured", 20000, 1.2, False, ()))


def week(rule, seconds, spread, measured, loaded, minutes, seed, need=150000.0):
    """Seven days of one computer under the shipped rule, a refused house, or today: solves full, shortened and killed,
    hours without a valid plan, and the longest time between two plans, minutes."""
    import random
    from heatpump_optimizer import work
    rng, cycle, end = random.Random(seed), minutes * 60.0, 7 * 86400.0
    stale = max(3 * cycle, 5400.0)  # coordinator.plan_stale_limit_minutes
    pace = work.Pace(need, need / seconds) if measured else work.Pace()
    t = last = longest = without = 0.0
    count, solve = collections.Counter(), 0
    while t < end:
        budget = None if rule == "today" else work.budget(pace, minutes, "refused" if rule == "refused" else "")
        slow = spread ** rng.uniform(-1, 1) * (3.0 if solve in loaded else 1.0)
        solve += 1
        units = need if budget is None else min(need, budget)
        took = units / (need / seconds) * slow
        if took > work.DEADLINE_S:
            count["killed"] += 1
            t += work.DEADLINE_S
            pace = work.after_timeout(pace, budget)
            continue
        count["full" if budget is None else "short"] += 1
        longest, without = max(longest, t + took - last), without + max(0.0, t + took - last - stale)
        last = t + took
        pace = work.after_solve(pace, budget, units, took)
        t = max(t + took, t - t % cycle + cycle)
    return count["full"], count["short"], count["killed"], (without + max(0.0, end - last - stale)) / 3600, longest / 60


def paces(draws=50):
    """Each computer's week, today and under the rule, the mean of ``draws``; a refused house's week must be today's in every one."""
    import statistics
    sys.path[:0] = [str(TREE / "custom_components"), str(TREE / "tests" / "hastub")]
    moved = 0
    for minutes in (30, 10, 120):
        print(f"a solve every {minutes} min: full / short / killed / hours without a valid plan / longest gap, min, in the worst draw")
        for title, *computer in COMPUTERS:
            weeks = {rule: [week(rule, *computer, minutes, seed) for seed in range(draws)] for rule in ("today", "refused", "rule")}
            moved += sum(a != b for a, b in zip(weeks["today"], weeks["refused"]))
            for rule in ("today", "rule"):
                mean = [statistics.mean(c) for c in zip(*weeks[rule])]
                print(f"  {title:24s} {rule:6s} {mean[0]:6.0f} {mean[1]:6.0f} {mean[2]:6.0f} {mean[3]:7.1f} {max(w[4] for w in weeks[rule]):7.0f}")
    print(f"RESULT refused_weeks_moved={moved}")
    return moved


HOUSES = '''
from heatpump_optimizer import work

class House(Plant):
    """The shared plant, with what its own rows never needed: a house without a store (the pump heats the emitters straight), and a second source."""
    def __init__(s, c, p, seed, tank):
        super().__init__(c, p, p.topology_layout == "two_tank_4way", False, seed, tank)
        s.store = bool(p.buffer_is_store or p.one_store); s.share = float(p.radiator_power_fraction) if s.two else 0.0
        # When and how much this household draws is a fact about people, which the product is told and learns: its hours, up to 15 % more or less.
        d = np.asarray(TM.ThermalModel(p).dhw_draw_rates(np.arange(96) / 4), float) if s.has_dhw else np.zeros(96)
        if s.has_dhw and d.sum() > 0: d = d * (float(c.get("dhw_daily_consumption", 200.0)) * 1.163e-3 * 35.0 * 4 / d.sum()) * (1 + np.random.default_rng(seed + 50).uniform(-0.15, 0.15))
        s.draw, s.wants = d, d > 0.5 * d.max() if d.max() > 0 else d > 0
        if not s.store: s.c = [0.05] + s.c[1:]; s.S[0] = [30.0, 30.0]
    def minute(s, q_el, q_dhw, extra, out, so, hour, set_t):
        h = 1 / 60; extra_slab = extra * h
        if s.store:
            s.S[0][0] += extra_slab / s.c[0]; s.step(True, q_el, q_dhw, out, so, hour, set_t, h)
        else:
            heat = q_el * s.cop(out, 35.0) * h + extra_slab
            s.T[0] += s.share * heat / s.c_air[0]; s.slab += (1 - s.share) * heat / s.c_slab
            s.step(bool(s.wood_on), 0.0, q_dhw, out, so, hour, set_t, h)

class Groups(House):
    """Three zone groups on the same store, valve or none: group 0 a slab, the others radiators, each beside the next."""
    def __init__(s, c, p, seed, tank):
        super().__init__(c, p, seed, tank); 
        r = np.random.default_rng(seed + 9); j = lambda x: float(x) * (1 + r.uniform(-0.15, 0.15)); g = list(p.zone_groups); share = sum(x.ua_share for x in g)
        s.gc = [j(x.thermal_mass_kwh_per_k) for x in g]; s.gl = [j(sum(s.ua_out) * x.ua_share / share) for x in g]; s.gu = [j(sum(s.ua) * x.ua_share / share) for x in g]
        s.air, s.gs = [20.6, 21.0, 21.4], 24.0; s.gm = 4.0; s.gk = 0.6; s.draws = s.draw
    def minute(s, q_el, q_dhw, extra, out, so, hour, set_t):
        h = 1 / 60; q = [0.0] * 3; ends = [s.gs, *s.air[1:]]
        if s.store:
            warm = max(s.air); flow = min(s.S[0][0], warm + 12 * (set_t - warm) + 2.0); q = [u * max(0.0, flow - t) for u, t in zip(s.gu, ends)]
            got = min(sum(q) * h, 0.5 * s.c[0] * max(0.0, s.S[0][0] - 20.0)); q = [x * got / max(sum(q) * h, 1e-9) for x in q]
            s.S[0][0] += extra * h / s.c[0]; a = got / s.c[0] / 2; s.S[0][0] -= a; s.S[0][1] -= a
        else: q = [(q_el * s.cop(out, 35.0) + extra) * u / sum(s.gu) for u in s.gu]
        keep = list(s.T), s.slab; s.step(False, q_el if s.store else 0.0, q_dhw, out, so, hour, set_t, h); s.T, s.slab = keep
        up = s.gk * (s.gs - s.air[0]); s.gs += (q[0] - up) * h / s.gm; q[0] = up; t = list(s.air)
        for z in range(3):
            n = sum(0.2 * (t[y] - t[z]) for y in (z - 1, z + 1) if 0 <= y < 3)
            s.air[z] += (q[z] + n + (0.3 + so * s.area * 2.5e-4) / 3 - s.gl[z] * (t[z] - out)) * h / s.gc[z]
        s.T = list(s.air); s.n = 3
    def step(s, *a):
        n, s.n = s.n, 0; super(House, s).step(*a); s.n = n
    def held(s): return sum(c * sum(x) for x, c in zip(s.S, s.c)) + s.gm * s.gs + sum(c * t for c, t in zip(s.gc, s.air)) + (s.c_dhw * s.dhw if s.has_dhw and not s.combi else 0.0) if hasattr(s, "air") else 0.0

def group_rows():
    """The first round's six shapes with zone groups, plain and with priced stops, over four price and climate days."""
    import plant_cells as P
    from heatpump_optimizer import const as K
    from heatpump_optimizer.zone_groups import ZoneGroupSpec, serialize_zone_groups
    L = lambda lay, d, b: {K.CONF_TOPOLOGY_LAYOUT: lay, **P.DHW[d], **P.BUFFER[b], K.CONF_MIXING_VALVE_MODE: "manual"}
    combi = [d for d in P.DHW if "combi" in d][0]; own = [d for d in P.DHW if P.DHW[d].get(K.CONF_DHW_ENABLED) and "combi" not in d][0]; off = [d for d in P.DHW if not P.DHW[d].get(K.CONF_DHW_ENABLED)][0]
    g = {K.CONF_MIXING_VALVE_MODE: "manual", "zone_groups": serialize_zone_groups(tuple(ZoneGroupSpec(f"g{k}", f"g{k}", thermal_mass_kwh_per_k=3.0 + k, ua_share=1.0 + .1 * k,
         **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.6} if k == 0 else {}), adjacency=((f"g{k-1}", .2),) if k else ()) for k in range(3)))}
    shapes = {"no store, no hot water": L("no_valve", off, "absent"), "no store, tank": L("no_valve", own, "absent"), "valve, no hot water": L("single_tank_valve", off, "large"), "valve, tank": L("single_tank_valve", own, "large"), "valve, combi": L("single_tank_valve", combi, "large")}
    return [["groups", f"{a}{b}", {"config": {"target_temperature": 21.0, "min_temperature": 20.0, "max_temperature": 23.0, **c, **g}, "price": pr, "climate": cl, "add": {"cfg": {"cycling_cost": 0.5} if b else {}}}]
            for a, c in shapes.items() for b in ("", ", start price") for pr, cl in (("winter_typical", "winter_cold"), ("shoulder", "shoulder"))]

def alone(s, p, hw_on, st_on, out, goal):
    """The pump by itself: hot water to its set point with 5 K hysteresis, the store by a heating curve, or the house by its loss."""
    full = float(p.max_electrical_power); loss = sum(s.ua_out); low = float(p.min_electrical_power or 0.0) if hasattr(p, "min_electrical_power") else 0.3
    set_dhw = float(p.dhw_max_temp); need = max(0.0, loss * (goal - out) - 0.3); qd = qs = 0.0
    if s.has_dhw:
        t = s.S[0][0] if s.combi else s.dhw; hw_on = t < set_dhw - (0.0 if hw_on else 5.0)
        if hw_on: qd = full
    if s.store and not s.combi:
        want = min(55.0, goal + 2 + need / max(sum(s.ua), 0.05)); t = s.S[0][1]; st_on = t < want + (2.0 if st_on else -2.0)
        qs = full * 0.6 if st_on and need > 0 and min(s.T) < goal + 0.5 else 0.0
    elif not s.store:
        ask = (need + 2 * loss * (goal - min(s.T))) / s.cop(out, 35.0); st_on = ask > (low / 2 if st_on else low); qs = min(full, max(ask, low)) if st_on else 0.0
    if qd: qs = 0.0
    return qs, qd, hw_on, st_on

NEED = {}
def play1(kind, name, w, arm):
    p, cfg, st0, px, ot, wi, ra, so = problem(kind, w); n = len(px); arm, _, v = arm.partition("@"); v = int(v or 0)
    groups = bool(getattr(p, "nzone_active", False))
    ot, wi, ra, so, px2 = (np.resize(np.asarray(x, float), 2 * n) for x in (ot, wi, ra, so, px))
    real_ot = ot - COLD
    asked = px2 * (1 + 1e-6 * np.random.default_rng(v).uniform(-1, 1, 2 * n)) if v else px2
    c = w["config"] if isinstance(w, dict) else {}; add = w.get("add", {}) if isinstance(w, dict) else {}
    s = (Groups if groups else House)(c, p, SEED, 50.0); held0 = s.held(); more = given(p, w, n)
    trace, bill, starts, was, spent, drop, cpu, first, r = [], 0.0, 0, False, [], {}, 0.0, None, None; hw_on = st_on = False; k0 = 0; kh = 0.0; short = worst = 0.0; full = shut = False
    goal = float(cfg.target_temp); set_t = (p.mixing_valve_target or p.comfort_ceiling) if mixing_valve.is_throttling(p.mixing_valve_mode) else 99.0
    for i in range(n):
        cyc = i // int(HOURS * 4)
        if i % int(HOURS * 4) == 0 and not (arm == "kill" and cyc == 1) and (arm != "alone" or not cyc):
            m = TM.ThermalModel(p); opt = O.HeatPumpOptimizer(m, cfg)
            units = float(arm) if arm[0].isdigit() else NEED[kind, name] / 2 if arm == "once" and cyc == 1 else 1.0 if arm == "alone" else None     # alone: only for the comfort series of the day
            f = [x[i:i + n] for x in (ot, wi, ra, so)]; roll = {k: np.roll(x, -i) for k, x in more.items()}
            t = time.process_time()
            asks = solve_inputs(initial_state=measured(s, real_ot[i]) if not groups else dataclasses.replace(measured(s, real_ot[i]), zone_temperatures=tuple(s.air), zone_slab_temperatures=(s.gs,) * 3), prices=asked[i:i + n], outdoor_temps=f[0], wind_speeds=f[1], precipitation=f[2], solar_radiation=f[3], start_time=START + timedelta(minutes=15 * i), **roll)
            r = opt.optimize(inputs=asks if units is None else work.shortened(p, asks, units, HOURS * 60))
            cpu += time.process_time() - t; k0 = i; spent.append(round(r.work_spent))
            if str(r.status).startswith("failed"): return dict(skip=str(r.status)[:80])
            if not cyc and arm == "none": NEED[kind, name] = r.work_spent
            for a, b in r.work_dropped.items(): drop[a] = drop.get(a, 0) + b
            if first is None:       # the day is scored on the user's own floors, not on the reserve a shortened plan keeps above them
                own = opt if units is None else O.HeatPumpOptimizer(TM.ThermalModel(p), cfg)
                own_plan = r if units is None else own.optimize(inputs=dataclasses.replace(asks, limits=dataclasses.replace(asks.limits, work_budget=1.0)))
                first = (own, SEEN[0]); owed = (own_plan if hasattr(own_plan, "_dhw_requirement") else own)._dhw_requirement; req = None if owed is None else np.array(owed, float)
            z = np.zeros(n); sp = np.asarray(r.power_schedule, float); hw = np.asarray(r.dhw_power_schedule, float) if len(r.dhw_power_schedule or ()) else z
            ex = np.asarray(r.source_kw_schedule, float) if r.source_kw_schedule is not None else z; vt = r.valve_target_schedule if len(r.valve_target_schedule or ()) else None
        k = i - k0; qx = 0.0
        if arm != "alone":
            qs, qd = float(sp[k]), float(hw[k]); qx = float(ex[k]) if len(ex) > k else 0.0
        for mn in range(15):
            if arm == "alone": qs, qd, hw_on, st_on = alone(s, p, hw_on, st_on, float(real_ot[i]), goal)
            a, b = (qs + qd, 0.0) if s.combi else (qs, qd)
            shut = s.store and float(np.mean(s.S[0])) > s.top_max - (5.0 if shut else 0.0)
            if shut: a = 0.0
            full = s.dhw > float(p.dhw_hard_max_temp) - (5.0 if full else 0.0)
            if full: b = 0.0            # the pump's own thermostats stand above any plan
            on = a + b > 0.05; starts += int(on and not was); was = on; bill += (a + b) * px2[i] / 60
            if s.has_dhw:
                top = max(x[0] for x in s.S) if s.combi else s.dhw; h = i / 4 + mn / 60
                if s.wants[i % 96]: kh += max(0.0, 45.0 - top) / 60
            s.minute(a, b, qx, float(real_ot[i]), float(so[i]), i / 4 + mn / 60, float(vt[k]) if vt is not None and arm != "alone" and set_t < 99 else set_t)
        if s.has_dhw and not s.combi and req is not None:       # against what the product itself asks of the tank at the end of this step
            gap = float(req[i]) - s.dhw; short += gap * (gap > 0.05); worst = max(worst, gap)
        bill += 0.25 * qx * float(px2[i]) * 0.5; trace.append(list(s.T))     # the second source's heat at half the power price per kWh
    opt, h = first; T = np.array([[21.0] * len(trace[0])] + trace); z = T.T[:, None, :]
    pen, pull = opt._comfort_terms_batch(z.mean(axis=0), z[0], z[-1], *h[:4], **({"zone_air": T.T[None]} if groups else {})); lo = float(cfg.min_temp); hi = float(cfg.max_temp)
    unit = (float(np.percentile(px, 25)) / 4 + float(np.mean(px)) / 3) / 2; gain = s.held() - held0; T = T[1:]
    return dict(number=round(bill - unit * gain + float(pen[0]) + float(pull[0]), 4), bill=round(bill, 3), end=round(-unit * gain, 3), comfort=round(float(pen[0]) + float(pull[0]), 3),
                under=round(float(np.maximum(lo - T.min(axis=1), 0).sum()) / 4, 3), hours=float((T.min(axis=1) < lo - 0.05).sum()) / 4, over=round(float(np.maximum(T.max(axis=1) - hi, 0).sum()) / 4, 3), starts=starts,
                water=round(kh, 3), short=round(short, 3), gap=round(worst, 3), missed=round(s.missed, 3), spent=spent, dropped=drop, cpu=round(cpu, 1))
'''


def play(args):
    load_plant()
    warnings.simplefilter("ignore")
    k, m = map(int, args.shard.split("/"))
    wanted = [r for r in rows_of(args.set) if not args.only or f"{r[0]} {r[1]}" in args.only.split("|")]
    if args.refusal == "on":
        wanted = [r for r in wanted if not reason(r[0], r[2])]
    with open(args.out, "w") as f:
        for kind, name, w in wanted[::args.every][k::m]:
            for arm in args.arms.split(","):
                try:
                    got = play1(kind, name, w, arm)
                except Exception as err:  # noqa: BLE001 - the tally reads it as unread
                    got = dict(error=f"{type(err).__name__}: {err}"[:200])
                print(json.dumps(dict(set=kind, row=name if SEED == 1 else f"{name} house {SEED}", climate=w["climate"], price=w["price"], arm=arm, **got)),
                      file=f, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parts = parser.add_subparsers(dest="part")
    one = parts.add_parser("play")
    for name in ("set", "out", "shard", "arms"):
        one.add_argument(name)
    one.add_argument("--hours", type=float, default=0.5)
    one.add_argument("--only")
    one.add_argument("--every", type=int, default=1)
    one.add_argument("--refusal", choices=("on", "off"), default="on")
    two = parts.add_parser("tally")
    two.add_argument("arm")
    two.add_argument("files", nargs="+")
    parts.add_parser("pace")
    asked = parser.parse_args()
    if asked.self_test:
        sys.exit(self_test())
    if asked.part == "pace":
        sys.exit(1 if paces() else 0)
    if asked.part == "tally":
        sys.exit(1 if tally(asked.arm, asked.files)["worse"] else 0)
    HOURS = asked.hours
    asked.out = os.path.abspath(asked.out)
    play(asked)
