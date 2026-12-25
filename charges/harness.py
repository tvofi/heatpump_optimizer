"""Take-out measurements for dhw_charges.py. Run from the tree under test (cwd).
Usage: harness.py plan C3|C4|C5|C1|C2 OUT.jsonl | harness.py time ROW OUT.jsonl | harness.py gil ROW OUT.jsonl
"""
import inspect, json, sys, threading, time, types
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import numpy as np
import golden
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp, optimizer as om

REPS = 15
ORIG = dict(cop=dc._cop_column, time=dc.time, run=dp.run_levels, beside=dp.beside_series, refill=dp.refill_premium)

# ---- take-outs (module attributes only) ----
src = inspect.getsource(dc.run_levels)
old = "p_min if p_min <= p_max else 0.0"
assert old in src
src = src.replace("max(0.1, p_max * 0.8, %s)" % old, "max(0.1, p_max * 0.8)")
assert old not in src.split('"""')[-1]
ns = dict(dc.__dict__); exec("from __future__ import annotations\n" + src, ns)

def plain_column(planner, ctx, temp):
    return planner._dhw_cop_profile(ctx.outdoor_temps, np.full(ctx.n_steps, temp), ctx.humidity)

TAKEOUT = {
    "C1": lambda: setattr(dc, "_cop_column", plain_column),
    "C2": lambda: setattr(dc, "time", types.SimpleNamespace(sleep=lambda *_a: None)),
    "C3": lambda: setattr(dp, "run_levels", ns["run_levels"]),
    "C4": lambda: setattr(dp, "beside_series", lambda *_a: None),
    "C4x": lambda: setattr(dp, "beside_series", lambda *_a: None),
    "C5": lambda: setattr(dp, "refill_premium", lambda *_a: (None, None)),
}

def restore():
    dc._cop_column, dc.time = ORIG["cop"], ORIG["time"]
    dp.run_levels, dp.beside_series, dp.refill_premium = ORIG["run"], ORIG["beside"], ORIG["refill"]

# ---- rows ----
def pump(lo, hi):
    return {"heat_pump_min_power": lo, "heat_pump_max_power": hi}

def rows(item):
    R = {}
    def add(name, **spec):
        R[name] = spec
    if item in ("C1", "C2"):
        S = golden.SCENARIOS
        for base in ("winter_single_dhw", "winter_two_zone_dhw", "extreme_prices", "dhw_cold_tank", "legionella_due", "horizon_48h"):
            spec = dict(S[base]); spec["opt_overrides"] = {**spec.get("opt_overrides", {}), "cycling_cost": 0.5}
            R[base + "+start0.5"] = spec
        add("cycling_cost(golden)", **S["cycling_cost"])
        add("everything_on(golden)", **S["everything_on"])
        add("winter_single_dhw+clamped", opt_overrides={"clamp_planned_levels": True})
    elif item == "C3":
        for lo, hi in ((3.0, 3.5), (2.0, 2.4), (1.5, 6.0), (3.0, 3.0)):
            tag = "%g/%g" % (lo, hi)
            add(tag + " typical", config_overrides=pump(lo, hi), opt_overrides={"cycling_cost": 0.5})
            add(tag + " typical clamped", config_overrides=pump(lo, hi), opt_overrides={"clamp_planned_levels": True})
            add(tag + " flat clamped", config_overrides=pump(lo, hi), price_profile="flat", opt_overrides={"clamp_planned_levels": True})
            add(tag + " extreme coldtank", config_overrides=pump(lo, hi), price_profile="winter_extreme",
                state_overrides={"dhw_temperature": 30.0}, opt_overrides={"cycling_cost": 0.5})
            add(tag + " typical unpriced", config_overrides=pump(lo, hi))
    elif item == "C4":
        for d in (0.0, 0.1, 0.2, 0.3):
            par = {"cop_partload_derate": d}
            add("d%g cold start" % d, param_overrides=par, opt_overrides={"cycling_cost": 0.5})
            add("d%g mild start" % d, param_overrides=par, weather_profile="winter_mild", opt_overrides={"cycling_cost": 0.5})
            add("d%g shoulder" % d, param_overrides=par, weather_profile="shoulder", price_profile="shoulder", opt_overrides={"cycling_cost": 0.5})
            add("d%g two_zone coldtank unpriced" % d, param_overrides=par, two_zone=True, state_overrides={"dhw_temperature": 38.0})
    elif item == "C4x":
        for d in (0.1, 0.2, 0.3):
            par = {"cop_partload_derate": d}
            add("d%g cold flat" % d, param_overrides=par, price_profile="flat", opt_overrides={"cycling_cost": 0.5})
            add("d%g cold extreme" % d, param_overrides=par, price_profile="winter_extreme", opt_overrides={"cycling_cost": 0.5})
            add("d%g cold clamped loss0.6" % d, param_overrides={**par, "house_heat_loss_scale": 0.6}, opt_overrides={"clamp_planned_levels": True})
    elif item == "C5":
        for prof in ("flat", "winter_typical", "winter_extreme", "winter_narrow"):
            for hi in (3.0, 4.0):
                add("%s 1/%g" % (prof, hi), price_profile=prof, config_overrides=pump(1.0, hi), opt_overrides={"cycling_cost": 0.5})
            add("%s 1/3 two_zone coldtank unpriced" % prof, price_profile=prof, config_overrides=pump(1.0, 3.0),
                two_zone=True, state_overrides={"dhw_temperature": 38.0})
    return R

# ---- solve with capture ----
def solve(spec):
    """golden.capture's own inputs; returns result, the last hot-water build's context, and timings."""
    got = {"builds": []}
    real_opt, real_lp = om.HeatPumpOptimizer.optimize, dp.DhwPlanner._plan_dhw_min_cost
    def optimize(self, **kw):
        w, c = time.perf_counter(), time.process_time()
        res = real_opt(self, **kw)
        got.update(wall=time.perf_counter() - w, cpu=time.process_time() - c, res=res, opt=self, inputs=kw["inputs"])
        return res
    def lp(self, ctx, *a, **k):
        got["builds"].append((ctx, k["initial_temp"], np.array(k["draw_rates"]), np.array(k["requirement"])))
        return real_lp(self, ctx, *a, **k)
    om.HeatPumpOptimizer.optimize, dp.DhwPlanner._plan_dhw_min_cost = optimize, lp
    try:
        golden.capture("harness_row", spec)
    finally:
        om.HeatPumpOptimizer.optimize, dp.DhwPlanner._plan_dhw_min_cost = real_opt, real_lp
    return got

def missed(got, requirement, lift):
    """Re-simulate the published hot water in the real tank: derate with the published space draw beside;
    with lift, every charging step under the pump minimum draws the minimum."""
    res, model = got["res"], got["opt"].model
    ctx, t0, draws, _ = got["builds"][-1]
    p = model.params
    plan = np.asarray(res.dhw_power_schedule, float)
    if lift:
        plan = np.where(plan > 1e-6, np.maximum(plan, p.min_electrical_power), 0.0)
    n = plan.size
    beside = np.asarray(res.power_schedule, float)[:n] if p.cop_partload_derate else None
    temps = model.simulate_dhw_only(t0, plan, ctx.outdoor_temps[:n], draws[:n], dt_hours=ctx.dt,
                                    humidity=ctx.humidity, exo_kw=ctx.tank_exo_kw, beside_kw=beside)
    gap = np.maximum(0.0, requirement[:n] - temps[1:])
    return float(gap.sum() * ctx.dt), float(gap.max()), float(temps[-1])

def measures(got, requirement):
    res = got["res"]
    d = np.asarray(res.dhw_power_schedule, float)
    s = np.asarray(res.power_schedule, float)
    p = got["opt"].model.params
    dh, mx, end = missed(got, requirement, False)
    ldh, lmx, lend = missed(got, requirement, True)
    return dict(obj=res.objective_value, breach=res.dhw_breach_cost, pred=res.predicted_cost, deferred=res.deferred_energy_cost,
                dhw_cost=res.dhw_heating_cost, degh=dh, maxK=mx, end=end, degh_floor=ldh, maxK_floor=lmx,
                dhw_kwh=float(d.sum() * 0.25), dhw_steps=int((d > 1e-6).sum()),
                under_min=int(((d > 1e-6) & (d < p.min_electrical_power - 1e-9)).sum()),
                status=res.status), d, s

def reached(item, spec):
    """Base solve with a probe on the item's function: did it run, and did it do anything."""
    stat = {"calls": 0, "active": 0, "miss": 0}
    def wrap(fn, active):
        def w(*a):
            out = fn(*a); stat["calls"] += 1; stat["active"] += bool(active(a, out)); return out
        return w
    if item == "C1":
        def col(planner, ctx, temp):
            before = len(dc._COP_COLUMNS.get(planner, {}))
            out = ORIG["cop"](planner, ctx, temp)
            stat["calls"] += 1; stat["miss"] += len(dc._COP_COLUMNS[planner]) - before
            return out
        dc._cop_column = col
    elif item == "C2":
        dc.time = types.SimpleNamespace(sleep=lambda x: (stat.__setitem__("calls", stat["calls"] + 1), time.sleep(x)))
    elif item == "C3":
        dp.run_levels = wrap(ORIG["run"], lambda a, out: ns["run_levels"](*a)[0] != out[0])
    elif item in ("C4", "C4x"):
        dp.beside_series = wrap(ORIG["beside"], lambda a, out: out is not None)
    elif item == "C5":
        dp.refill_premium = wrap(ORIG["refill"], lambda a, out: out[1] is not None)
    got = solve(spec); restore()
    return got, stat

def plan_cmd(item, out):
    for name, spec in rows(item).items():
        restore()
        a, stat = reached(item, spec)
        req = a["builds"][-1][3]
        a2 = solve(spec)
        TAKEOUT[item](); b = solve(spec); restore()
        ma, da, sa = measures(a, req); mb, db, sb = measures(b, req)
        aa = measures(a2, req)[1:]
        row = dict(item=item, row=name, reached=stat, AA_equal=aa[0].tobytes() == da.tobytes() and aa[1].tobytes() == sa.tobytes(),
                   dhw_equal=da.tobytes() == db.tobytes(), space_equal=sa.tobytes() == sb.tobytes(),
                   req_equal=np.array_equal(req, b["builds"][-1][3]), A=ma, B=mb)
        with open(out, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(name, row["dhw_equal"], row["space_equal"], flush=True)

def plan_bytes(got):
    return np.asarray(got["res"].dhw_power_schedule).tobytes() + np.asarray(got["res"].power_schedule).tobytes()

START = time.monotonic()

def time_cmd(names, out):
    for name in names.split(","):
        time_row(name, out)

def time_row(name, out):
    """Resumable: one line per repeat; runs until REPS lines exist for the row or BUDGET_S is spent."""
    spec = rows("C1")[name]
    path = out
    try:
        done = sum(json.loads(l)["row"] == name for l in open(path))
    except FileNotFoundError:
        done = 0
    if done >= REPS or time.monotonic() - START > 170:
        return
    restore()
    ref = plan_bytes(solve(spec))  # warm-up, the reference plan
    last = 0.0
    while done < REPS and time.monotonic() - START + last < 200:
        t0 = time.monotonic()
        line = {"row": name, "rep": done}
        for arm in ("A", "C1", "C2", "A2"):
            restore()
            if arm in TAKEOUT:
                TAKEOUT[arm]()
            g = solve(spec)
            line[arm] = {"wall": g["wall"], "cpu": g["cpu"], "equal": plan_bytes(g) == ref}
        restore()
        if done == 0:
            line["c1"], line["sleeps"] = reached("C1", spec)[1], reached("C2", spec)[1]["calls"]
        with open(path, "a") as f:
            f.write(json.dumps(line) + "\n")
        done += 1
        last = time.monotonic() - t0
    print(name, "reps", done)

def gil_cmd(name, out):
    spec = rows("C1")[name]
    restore(); solve(spec)
    G = {k: {"solve_max_ms": [], "program_max_ms": []} for k in ("A", "C2", "A2")}
    real_opt, real_plan = om.HeatPumpOptimizer.optimize, dc._StoreProgram.plan
    for _ in range(REPS):
        for arm in G:
            restore()
            if arm == "C2":
                TAKEOUT["C2"]()
            wakes, windows, stop, ready = [], [], threading.Event(), threading.Event()
            def ticker():
                ready.set()
                while not stop.is_set():
                    t = time.perf_counter(); time.sleep(0.001); wakes.append((t, time.perf_counter()))
            def plan(self, may_start):
                t = time.perf_counter(); r = real_plan(self, may_start); windows.append((t, time.perf_counter())); return r
            def optimize(self, **kw):
                th = threading.Thread(target=ticker); th.start(); ready.wait()
                time.sleep(0.01)
                t = time.perf_counter(); r = real_opt(self, **kw); windows.insert(0, (t, time.perf_counter()))
                stop.set(); th.join(); return r
            om.HeatPumpOptimizer.optimize, dc._StoreProgram.plan = optimize, plan
            try:
                golden.capture("harness_row", spec)
            finally:
                om.HeatPumpOptimizer.optimize, dc._StoreProgram.plan = real_opt, real_plan
            def longest(spans):
                return 1000 * max((b - a for a, b in wakes if any(a < e and b > s for s, e in spans)), default=0.0)
            G[arm]["solve_max_ms"].append(longest(windows[:1]))
            G[arm]["program_max_ms"].append(longest(windows[1:]))
    restore()
    with open(out, "a") as f:
        f.write(json.dumps(dict(row=name, G=G, program_calls=len(windows) - 1)) + "\n")
    print(name, {k: round(float(np.median(v["program_max_ms"])), 2) for k, v in G.items()})

if __name__ == "__main__":
    cmd, arg, out = sys.argv[1:4]
    if cmd == "rows":
        print("\n".join(rows(arg)))
    else:
        {"plan": plan_cmd, "time": time_cmd, "gil": gil_cmd}[cmd](arg, out)
