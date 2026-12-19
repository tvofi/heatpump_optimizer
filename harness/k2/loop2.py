"""V2 independent closed-loop harness for D0-k2-1 (own loop, own scoring; reuses only the finder's cell builder).

Own metric (one line): realised energy SEK of the plant-executed schedule over the arm-driven window PLUS a common
  continuation: from each arm's end state, the PRODUCTION solver drives a further C hours (same prices/weather), so a
  cheaper day that leaves a colder house/buffer pays it back; reported with room-floor deficit (K*h, per zone, below
  min_temp), degree-hours below target_temp (comfort-pull proxy) and end-state temperatures.
Arms: prod | ladder:F[,F2] (production _space_only_starts + one cheapest-first start per fraction F of the set's mean
  start energy) | seeds (finder's 5 extra structured starts in every _multi_start_minimize call, prev plan shifted).
Run from the worktree root: PYTHONPATH=tests/hastub python3 ../v2k2/loop2.py CELL --arm ARM [--replan R] [--hours H]
  [--offset STEPS] [--cont HOURS] [--price P] [--out F]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
os.environ.pop("HPO_LADDER_ADD", None)  # never let the finder's patch in; arms patch explicitly
import sys, copy, json, time, argparse
from unittest import mock
WT = os.getcwd()
S2 = os.path.join(WT, "dev/audit/rounds/round12/D0/s2")
sys.path.insert(0, S2)
import cells  # noqa
import race  # noqa  (only for race._seeds in the 'seeds' arm, the finder's challenger)
import numpy as np  # noqa
import heatpump_optimizer.optimizer as om  # noqa
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries  # noqa

REAL_MS = om._multi_start_minimize
REAL_SOS = om._space_only_starts


def ladder_starts(fracs):
    def patched(model, state, target, initial_power, reference_power, prices, bounds, p_max, dt):
        st = REAL_SOS(model, state, target, initial_power, reference_power, prices, bounds, p_max, dt)
        lo = np.array([b[0] for b in bounds], float); hi = np.array([b[1] for b in bounds], float)
        e_kwh = float(np.mean([np.sum(np.clip(np.asarray(s, float), lo, hi)) for s in st])) * dt
        pr = np.asarray(prices, float)[:lo.size]
        extra = [np.clip(om._price_ranked_start(pr, f * e_kwh, p_max, dt), lo, hi) for f in fracs]
        return om._unique_starts(list(st) + extra)
    return patched


def solve(rec, arm, prev, R):
    prices = np.asarray(rec.inputs.forecast.prices, float)
    opt = rec.optimizer()
    if prev is not None:
        opt._prev_shipped_plan = np.asarray(prev, float)
    patches = []
    if arm.startswith("ladder:"):
        patches.append(mock.patch.object(om, "_space_only_starts", ladder_starts([float(x) for x in arm[7:].split(",")])))
    if arm == "seeds":
        sh = None if prev is None else np.concatenate([prev[R:], np.repeat(prev[-1:], R)])
        def wrapped(objective, candidates, bounds, args=(), maxiter=300, batch_objective=None, move_starts=lambda c, m: c):
            c = list(candidates) + race._seeds(list(candidates), bounds, prices, sh)
            return REAL_MS(objective, c, bounds, args, maxiter, batch_objective, move_starts)
        patches.append(mock.patch.object(om, "_multi_start_minimize", wrapped))
    for p in patches: p.start()
    try:
        return opt.optimize(inputs=rec.inputs)
    finally:
        for p in patches: p.stop()


def run(line, arm, R, hours, offset, cont, price_override):
    price, weather, topo, dhw, plant, h = cells.parse_cell(line)
    if price_override: price = price_override
    config = cells.cell_config(topo, dhw, plant)
    rec0, _ = cells.build_record(config, price, weather, h, offset=offset)
    plant_m = ThermalModel(copy.deepcopy(rec0.params))
    two = bool(getattr(rec0.params, "two_zone_enabled", False))
    cfg = rec0.config
    n_arm, n_cont = int(hours * 4), int(cont * 4)
    total = n_arm + n_cont
    pr, ot, wi, ra, so = cells._series(price, weather, cells.golden_start() if hasattr(cells, "golden_start") else __import__("golden").START,
                                       (offset + total + 8) / 4.0)
    state = copy.deepcopy(rec0.inputs.state)
    P, D, Z1, Z2 = [], [], [], []
    prev = None; end_arm = None; t0 = time.process_time()
    step = 0
    while step < total:
        a = arm if step < n_arm else "prod"
        if step == n_arm:
            end_arm = copy.deepcopy(state)
        rec, _ = cells.build_record(config, price, weather, h, offset=offset + step, state=state)
        res = solve(rec, a, prev, R)
        pw = np.asarray(res.power_schedule, float)
        dpw = race._dhw_of(res, pw)
        prev = pw.copy()
        r = min(R, total - step, pw.size, (n_arm - step) if step < n_arm else total - step)
        vt = getattr(res, "valve_target_schedule", None)
        vt = None if vt is None or len(vt) < r else np.asarray(vt, float)[:r]
        if vt is not None and not np.all(np.isfinite(vt)): vt = None
        g = offset + step
        end = []
        out = plant_m.simulate_trajectory_with_dhw(
            state, pw[:r], dpw[:r],
            WeatherSeries(outdoor_temps=ot[g:g + r], wind_speeds=wi[g:g + r], precipitation=ra[g:g + r], solar_radiation=so[g:g + r]),
            step_hours=om._step_clock(rec.inputs.start_time, r, 0.25)[1], dt_hours=0.25, valve_targets=vt, end_state=end)
        for j in range(1, r + 1):
            Z1.append(float(out[2][j]) if two else float(out[0][j])); Z2.append(float(out[3][j]) if two else float(out[0][j]))
        P += list(pw[:r]); D += list(dpw[:r]); state = end[-1]; step += r
    if end_arm is None: end_arm = copy.deepcopy(state)
    P, D, Z1, Z2 = map(np.array, (P, D, Z1, Z2)); prw = pr[offset:offset + total]
    sek = prw * (P + D) * 0.25
    def zs(a, sl):
        return {"def_Kh": float(np.maximum(0, cfg.min_temp - a[sl]).sum() * 0.25),
                "below_target_Kh": float(np.maximum(0, cfg.target_temp - a[sl]).sum() * 0.25),
                "mean": float(a[sl].mean())}
    A, Cn = slice(0, n_arm), slice(n_arm, total)
    on = (P + D) > 0.05
    return {"cell": line, "arm": arm, "R": R, "hours": hours, "offset": offset, "cont": cont, "price": price,
            "sek_arm": float(sek[A].sum()), "sek_cont": float(sek[Cn].sum()), "sek_total": float(sek.sum()),
            "kwh_arm": float(((P + D)[A]).sum() * 0.25),
            "z1_arm": zs(Z1, A), "z2_arm": zs(Z2, A), "z1_cont": zs(Z1, Cn) if n_cont else None, "z2_cont": zs(Z2, Cn) if n_cont else None,
            "starts_arm": int(np.sum(on[A][1:] & ~on[A][:-1]) + int(on[0])),
            "end_arm": {k: getattr(end_arm, k) for k in ("upper_floor_temperature", "lower_floor_temperature", "slab_temperature", "buffer_tank_temperature", "room_temperature")},
            "min_temp": float(cfg.min_temp), "target_temp": float(cfg.target_temp),
            "cpu_s": round(time.process_time() - t0, 1), "load1": os.getloadavg()[0]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cell"); ap.add_argument("--arm", default="prod")
    ap.add_argument("--replan", type=int, default=8); ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--offset", type=int, default=0); ap.add_argument("--cont", type=float, default=0)
    ap.add_argument("--price", default=None); ap.add_argument("--out")
    a = ap.parse_args()
    r = run(a.cell, a.arm, a.replan, a.hours, a.offset, a.cont, a.price)
    print("RESULT", json.dumps(r), flush=True)
    if a.out:
        with open(a.out, "a") as f: f.write(json.dumps(r) + "\n")
