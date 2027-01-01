"""D0.M6 / D0.M8: closed-loop days on the followed plant, production against challengers.

Metric: realised = sum(price * grid power * dt) over the followed days + the refill
  price of the heat the arm ends with less than production (`end_sek`), with
  floor/ceiling degree-hours, tank shortfall and compressor starts beside it.
  mask = whether the arm's trajectory equals production's one re-plan later.
Arms: prod (production); aug (every multi-start also descends from the race's
  structured seeds and all-off); first (the race's winning plan executed for one
  re-plan interval, production after: the one-re-plan masking test); model (the
  optimizer given the plant's own loss: M8's C_same under a plant error); moved
  (production, its hot water after decomp.py's single-step moves, at every re-plan); iter (`_co_optimize` to its fixed point).
Hooks: heatpump_optimizer.optimizer:_multi_start_minimize through HeatPumpOptimizer.optimize.
Perturbation: `--drop-starts` cuts production to its first start; realised must go UP.
Null control: the `flat` cells of the same list.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/loop.py
  --cells FILE|c1,c2 [--arms prod,aug,first,model] [--days 1] [--replan 30]
  [--plant-error 1.0] [--out FILE] [--jobs 4]
Expected: see results/loop_summary.txt. Tolerance +-0.5 pct points.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud box.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import argparse, copy, dataclasses, json, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import d0s3_lib as L
from heatpump_optimizer.zone_physics import WalkTrail
from heatpump_optimizer.thermal_model import ThermalModel
DT = 0.25

def scaled(params, f):
    p = copy.deepcopy(params)
    if f != 1.0:
        p.heat_loss_coefficient *= f; p.upper_floor_heat_loss *= f; p.lower_floor_heat_loss *= f
    return p

def system(name):
    """(optimizer, inputs at step 0); a coordinator capture or a grid cell."""
    if name.startswith("coord/"):
        return L.coord_record(*name.split("/")[1:])
    b = L.build(name)
    return b["optimizer"], L.inputs_of(b)

def seeds_aug(call):
    n = len(call.bounds)
    return L.structured_seeds(call) + [np.zeros(n)]

def rolled(inp, k, state, start):
    """The day-periodic feed k steps on (every grid profile and coordinator feed repeats daily)."""
    fc = {}
    for f in dataclasses.fields(inp.forecast):
        v = getattr(inp.forecast, f.name)
        if isinstance(v, np.ndarray) and f.name != "price_known":
            day = v if len(v) >= 96 else None
            v = np.roll(v, -(k % 96) if len(v) == 96 else -k) if day is not None else v
        fc[f.name] = v
    return dataclasses.replace(inp, state=state, start_time=start, forecast=dataclasses.replace(inp.forecast, **fc))

def run(name, arm, days, replan, err, first_x=None, drop=False):
    opt, inp0 = system(name)
    if len(inp0.forecast.prices) < 96:  # a 6 h plan follows a full day: the loop reads the 24 h cell's feed
        _, full = system("/".join(name.split("/")[:5] + ["24h"]))
    else:
        full = inp0
    H = len(inp0.forecast.prices)
    base = opt.model.params
    plant = ThermalModel(scaled(base, err))
    if arm == "model":
        opt = L.om.HeatPumpOptimizer(ThermalModel(scaled(base, err)), opt.config)
    every = max(1, int(round(replan / 60 / DT)))
    state, T = inp0.state, int(days * 96)
    xs, ds, rooms, tanks, starts, plan, ends, statuses = [], [], [], [], [], None, [], []
    gains = []
    orig = L.ORIG_MS
    def cut(objective, candidates, *a, **k):
        return orig(objective, list(candidates)[:1], *a, **k)
    if drop:
        L.ORIG_MS = cut
    passes = None
    if arm == "iter":  # `_co_optimize` repeated to its fixed point (decomp.py)
        import decomp
        passes = decomp.mock.patch.object(L.om.HeatPumpOptimizer, "_co_optimize", decomp.iterate(gains)); passes.start()
    try:
        for k in range(T):
            now = inp0.start_time + timedelta(hours=k * DT)
            f = rolled(full, k, state, now)
            if k % every == 0:
                ff = f if H >= 96 else dataclasses.replace(f, forecast=dataclasses.replace(f.forecast, **{
                    q.name: getattr(f.forecast, q.name)[:H] for q in dataclasses.fields(f.forecast)
                    if isinstance(getattr(f.forecast, q.name), np.ndarray)}))
                if plan is not None:
                    opt._prev_shipped_plan = np.asarray(plan.power_schedule, dtype=float).copy()  # solve_pipeline._optimizer
                if arm == "moved":  # production's plan, its hot water after decomp.py's single-step moves
                    import decomp
                    plan, mv = decomp.moves(dict(optimizer=opt), 240, ff)
                    space, dhw = (np.asarray(v, dtype=float) for v in mv["pair"])
                    gains.append(mv["move_gain"]); statuses.append(plan.status)
                    if k == every:
                        second = space.copy()
                else:
                  with L.Capture(seeds_aug if arm == "aug" else None) as cap:
                      plan = opt.optimize(inputs=ff)
                  if not cap.calls:
                    raise RuntimeError(f"fallback plan at step {k}: {plan.status}")
                  statuses.append(plan.status)
                  space = np.asarray(plan.power_schedule, dtype=float)
                  if arm == "first" and k == 0 and first_x is not None:
                    space = np.asarray(first_x, dtype=float)
                  dhw = np.asarray(plan.dhw_power_schedule, dtype=float) if plan.dhw_power_schedule is not None and len(plan.dhw_power_schedule) else np.zeros(H)
                  if k == every:
                    second = space.copy()
            o = k % every
            sp, dp = float(space[o]), float(dhw[o])
            fc = f.forecast
            ws = L.WeatherSeries(outdoor_temps=fc.outdoor_temps[:1], wind_speeds=fc.wind_speeds[:1],
                                 precipitation=fc.precipitation[:1], solar_radiation=fc.solar_radiation[:1])
            trail = WalkTrail()
            w = plant.simulate_trajectory_with_dhw(
                initial_state=state, space_power_schedule=np.array([sp]), dhw_power_schedule=np.array([dp]), weather=ws,
                step_hours=np.array([now.hour + now.minute / 60.0]), dt_hours=DT, trail=trail)
            end = trail.states[-1]
            hot = float(end.dhw_temperature) >= base.dhw_legionella_temp - 1.0
            state = dataclasses.replace(end, outdoor_temperature=float(fc.outdoor_temps[0]),
                                        dhw_hours_since_legionella=0.0 if hot else (state.dhw_hours_since_legionella or 0.0) + DT)
            zones = [w[2][-1], w[3][-1]] if base.two_zone_enabled else [w[0][-1]]
            xs.append(sp); ds.append(dp); tanks.append(float(end.dhw_temperature)); rooms.append((float(min(zones)), float(max(zones))))
    finally:
        L.ORIG_MS = orig
        if passes is not None:
            passes.stop()
    x, d = np.array(xs), np.array(ds)
    n = T
    per = np.resize(np.asarray(full.forecast.prices, dtype=float)[:96], n)
    pv = full.forecast.pv_surplus
    pv = np.zeros(n) if pv is None else np.resize(np.asarray(pv, dtype=float)[:96], n)
    exp = float(getattr(opt.config, "pv_export_price", 0.0) or 0.0)
    tot = x + d
    cov = np.minimum(tot, pv)
    cost = float(np.sum((tot - cov) * per + cov * np.minimum(per, exp)) * DT) if pv.any() else float(np.sum(tot * per) * DT)
    lo, hi = zip(*[opt.config.get_temp_bounds((inp0.start_time + timedelta(hours=(i + 1) * DT)).hour + ((inp0.start_time + timedelta(hours=(i + 1) * DT)).minute) / 60.0,
                                              inp0.start_time + timedelta(hours=(i + 1) * DT)) for i in range(n)])
    rm = np.array(rooms)
    # heat left behind, at the refill price production itself settles with
    caps = {f.name: getattr(state, f.name) for f in dataclasses.fields(state)
            if f.name in ("room_temperature", "slab_temperature", "upper_floor_temperature", "lower_floor_temperature", "buffer_tank_temperature", "dhw_temperature", "wood_tank_temperature")}
    refill = float(L.om._refill_price(np.asarray(full.forecast.prices, dtype=float)))
    cop = float(plant.compute_cop(float(np.mean(full.forecast.outdoor_temps))))
    on = x > 0.05
    return dict(cost=cost, kwh=float(tot.sum() * DT), x=x, d=d, below=float(np.maximum(0, np.array(lo) - rm[:, 0]).sum() * DT),
                above=float(np.maximum(0, rm[:, 1] - np.array(hi)).sum() * DT), mean_room=float(rm[:, 0].mean()), min_room=float(rm[:, 0].min()),
                min_tank=float(min(tanks)), tank=tanks, dhw_sek=float(np.sum(d * per) * DT), dhw_starts=int(np.sum((d[1:] > 0.05) & (d[:-1] <= 0.05)) + (d[0] > 0.05)), plan_gain=float(sum(gains)), tank_short=tank_short(opt, base, tanks, inp0.start_time), starts=int(np.sum(on[1:] & ~on[:-1]) + on[0]), peak=float(tot.max()), end=caps, refill=refill, cop=cop,
                second=second if T > every else None, bad=[s for s in statuses if s != "optimal"], params=base)

def tank_short(opt, p, tanks, start):
    """(K-hours the executed tank is under the floor inside the windows, worst K) by the plan's own requirement floor."""
    if not p.dhw_enabled:
        return 0.0, 0.0
    from heatpump_optimizer.dhw_schedule import hour_in_windows, parse_windows
    win = parse_windows("06:00-08:30, 17:00-22:00")
    g = [max(0.0, p.dhw_min_temp - t) if hour_in_windows((w := start + timedelta(hours=i * DT)).hour + w.minute / 60, win) else 0.0
         for i, t in enumerate(tanks, 1)]
    return float(sum(g) * DT), float(max(g))

def store_kwh(p, end, two_zone):
    """kWh of heat in the stores above 0 degC, by the model's own masses."""
    e = 0.0
    if two_zone:
        e += p.upper_floor_thermal_mass * end["upper_floor_temperature"] + p.lower_floor_thermal_mass * end["lower_floor_temperature"]
    else:
        e += p.room_thermal_mass * end["room_temperature"]
    e += p.slab_thermal_mass * end["slab_temperature"]
    if p.buffer_is_store:
        e += p.buffer_tank_thermal_mass * end["buffer_tank_temperature"]
    if p.dhw_enabled:
        e += p.dhw_tank_thermal_mass * end["dhw_temperature"]
    return float(e)

def one(job):
    name, arms, days, replan, err, x, drop = job
    t0, w0 = time.process_time(), time.thread_time()
    out = dict(cell=name, days=days, replan=replan, err=err, arms={})
    try:
        ref = None
        for arm in arms:
            if arm == "first":
                if x is None:
                    continue
                m = max(1, int(round(replan / 60 / DT)))
                d1 = float(np.max(np.abs(np.asarray(x[0][:m]) - np.asarray(x[1][:m]))))
                out["first_interval_diff_kw"] = d1
                if d1 <= 0.05:  # nothing executed before the next re-plan differs: the gap is not acted on here
                    continue
            r = run(name, arm, days, replan, err, x[0] if x else None, drop)
            row = {k: r[k] for k in ("cost", "kwh", "below", "above", "mean_room", "min_room", "min_tank", "starts", "peak", "bad", "end", "tank_short", "dhw_sek", "dhw_starts", "plan_gain")}
            if ref is None:
                ref = r
            tz = r["params"].two_zone_enabled
            dh = store_kwh(r["params"], ref["end"], tz) - store_kwh(r["params"], r["end"], tz)
            row["end_sek"] = dh * r["refill"] / max(r["cop"], 1e-6)
            row["realised"] = r["cost"] + row["end_sek"]
            row["l1_kwh"] = float(np.abs(r["x"] - ref["x"]).sum() * DT)
            row["step0"] = (float(r["x"][0]), float(ref["x"][0]))
            if r["second"] is not None and ref["second"] is not None:
                row["replan_l1_kwh"] = float(np.abs(r["second"] - ref["second"]).sum() * DT)
            out["arms"][arm] = row
    except Exception as e:  # noqa: BLE001 - a loop that cannot run is reported by name
        out["error"] = f"{type(e).__name__}: {e}"
    out["tf"] = (time.process_time() - t0) / max(1e-9, time.thread_time() - w0)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", required=True); ap.add_argument("--arms", default="prod,aug,first"); ap.add_argument("--days", type=float, default=1)
    ap.add_argument("--replan", type=int, default=30); ap.add_argument("--plant-error", type=float, default=1.0)
    ap.add_argument("--race", default=os.path.join(HERE, "results", "race.jsonl")); ap.add_argument("--drop-starts", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "loop.jsonl")); ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    cells = open(a.cells).read().split() if os.path.exists(a.cells) else a.cells.split(",")
    xs = {}
    if os.path.exists(a.race):
        xs = {r["cell"]: (r["x"], r["px"]) if r.get("x") else None for r in map(json.loads, open(a.race))}
    key = lambda r: (r["cell"], r["days"], r["replan"], r["err"], a.drop_starts)
    done = {key(r) for r in map(json.loads, open(a.out))} if os.path.exists(a.out) else set()
    jobs = [(c, a.arms.split(","), a.days, a.replan, a.plant_error, xs.get(c), a.drop_starts) for c in cells
            if (c, a.days, a.replan, a.plant_error, a.drop_starts) not in done]
    with ProcessPoolExecutor(a.jobs) as ex, open(a.out, "a") as f:
        for fu in as_completed([ex.submit(one, j) for j in jobs]):
            f.write(json.dumps(fu.result()) + "\n"); f.flush()
    rows = [r for r in map(json.loads, open(a.out)) if "error" not in r]
    print(f"RESULT loops={len(rows)} count")
    for arm in a.arms.split(","):
        g = [r["arms"]["prod"]["realised"] - r["arms"][arm]["realised"] for r in rows if arm in r["arms"] and "prod" in r["arms"]]
        print(f"RESULT realised_gain_{arm}={sum(g):.4f} SEK over {len(g)} loops")
    print(f"RESULT realised_prod={sum(r['arms']['prod']['realised'] for r in rows if 'prod' in r['arms']):.4f} SEK")
    print(f"RESULT thread_factor={max((r['tf'] for r in rows), default=0):.3f} ratio\nRESULT load1={L.load1():.2f} load\nRESULT swapins={L.swapins()} count")
