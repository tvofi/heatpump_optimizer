"""D0.M2/M3: a dynamic program as outer bound on the shipped hot-water plan, the space plan fixed.

METRIC  gain = SEK the shipped `dhw_power_schedule` costs above the cheapest schedule a DP finds on the planner's
        own tank walk (`simulate_dhw_only`), per d0-grid dhw cell; `gain_play` re-scores both by production's `_played_plan`.
PARITY  per step: tank >= min(requirement - the planner's own 0.05 K tolerance, shipped tank); tank <= max(everyday ceiling, shipped tank); end tank >=
        shipped end tank; level 0 or >= the planner's least block (0.6 kW) and <= its run power (4.8 kW);
        space + hot water <= pump maximum. Checked on the true walk after the DP, not on its grid.
RUN     PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/dhw_dp.py --shard 0/4 --out DIR [--cells a,b]
PERTURB --floor-power X: heat_pump_min_power X (default 1.0); the least block is 0.6 X, so the rounding gain moves with it.
SHA 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4 vCPU Linux container. No timing is claimed.
"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D0/s1")
from cells import build, total, om, swapins  # noqa: E402  (pins threads before numpy)
import argparse, glob, json, os, subprocess, time, traceback, warnings  # noqa: E402,E401
from unittest import mock  # noqa: E402
import numpy as np  # noqa: E402
import cells as cells_mod  # noqa: E402

warnings.filterwarnings("ignore")
STRICT = [False]  # --close-shortfall: the floor is the requirement itself, also where the shipped plan misses it
PLAYED, DT, GRID = om._played_plan, 0.25, 0.01


def solve(cell):
    opt, inp = build(cell)
    pl = []

    def rec(o, *a, **k):
        r = PLAYED(o, *a, **k)
        pl.append((a, (o._space_avail, o._dhw_requirement), r.objective_value + r.dhw_breach_cost))
        return r
    with mock.patch.object(om, "_played_plan", rec):
        p = opt.optimize(inputs=inp)
    a, st, _ = min(pl, key=lambda z: abs(z[2] - total(p)))
    opt._space_avail, opt._dhw_requirement = st
    return opt, inp, p, a, st


def dp(opt, inp, a, st):
    """The first margin whose plan passes parity on the true walk and in production's own breach price."""
    for margin in (0.03, 0.01, -0.02):
        row = bound(opt, inp, a, st, margin)
        row["ok"] = row["ok"] and row["breach"][1] <= row["breach"][0] + 1e-6
        if row["ok"]:
            break
    return row


def bound(opt, inp, a, st, margin):
    h, draws = a[0], np.asarray(a[3], float)
    space, dhw = np.asarray(a[4], float), np.asarray(a[5], float)
    m, n, t0 = opt.model, len(dhw), float(inp.state.dhw_temperature)
    out, price, pm = np.asarray(h.outdoor_temps, float), np.asarray(h.prices, float), m.params
    hum = None if h.humidity is None else np.asarray(h.humidity, float)
    pmax = float(pm.max_electrical_power)
    least = max(om.runs.LEAST_HOT_WATER_KW, 0.6 * pm.min_electrical_power)

    def walk(d):
        return np.asarray(m.simulate_dhw_only(t0, d, out, draws, DT, hum), float)
    base = walk(dhw)
    req = np.asarray(getattr(st[1], "owed", st[1]), float)[:n]
    lo = np.minimum(req - margin, base[1:])  # inside the planner's own 0.05 K shortfall tolerance
    if STRICT[0]:
        lo = req - max(margin, 0.0)
    hi = np.maximum(float(pm.dhw_max_temp), base[1:])
    end = base[-1]
    knots = np.arange(np.floor(min(lo.min(), base.min())) - 6, np.ceil(hi.max()) + 2.0, 1.0)
    lv = np.r_[0.0, np.linspace(least, 0.8 * pmax, 12)]
    grid = np.arange(knots[0], knots[-1], GRID)
    memo = {}

    def table(k):
        key = (out[k], draws[k], None if hum is None else hum[k])
        if key not in memo:
            one = slice(k, k + 1)
            memo[key] = np.array([[float(m.simulate_dhw_only(t, np.array([q]), out[one], draws[one], DT,
                                                             None if hum is None else hum[one])[-1]) for t in knots] for q in lv])
        return memo[key]

    def cell_of(t):
        return np.clip(np.rint((t - grid[0]) / GRID).astype(int), 0, len(grid) - 1)

    def landings(k, temps):
        """(level, next tank) of every action from each of ``temps``: the fixed levels, then a fill to the
        ceiling and a just-enough charge to the floor, levels below the least block refused (inf cost)."""
        tab = table(k)
        nts = np.array([np.interp(temps, knots, row) for row in tab])
        qs = np.repeat(lv[:, None], len(temps), 1)
        room = max(pmax, space[k] + dhw[k]) - space[k] + 1e-9
        for target in (hi[k] - 0.002, lo[k] + 0.012):
            slope = (nts[1] - nts[0]) / lv[1]  # low levels only: the walk clips at 60 C
            q = lv[1] + (target - nts[1]) / slope
            good = (q >= lv[1]) & (q <= lv[-1])
            qs = np.vstack([qs, np.where(good, q, np.inf)])
            nts = np.vstack([nts, np.where(good, target, -np.inf)])
        ok = (qs <= room) | (qs == 0)
        ok &= (nts >= lo[k] - 1e-9) & (nts <= hi[k] + 1e-9)
        return qs, nts, ok
    value = np.where(grid >= end, 0.0, np.inf)
    policy = []
    for k in range(n - 1, -1, -1):
        qs, nts, ok = landings(k, grid)
        c = np.where(ok, price[k] * np.where(ok, qs, 0.0) * DT + value[cell_of(np.where(ok, nts, grid[0]))], np.inf)
        arg = np.argmin(c, axis=0)
        best = c[arg, np.arange(len(grid))]
        value = best
        policy.append(arg)
    policy = policy[::-1]
    d, t = np.zeros(n), t0
    feasible = bool(np.isfinite(value[cell_of(np.array([t0]))[0]]))
    for k in range(n):
        j = int(policy[k][cell_of(np.array([t]))[0]])
        qs, nts, _ = landings(k, np.array([t]))
        if np.isfinite(qs[j, 0]):
            d[k], t = float(qs[j, 0]), float(nts[j, 0])
        else:
            feasible = False
    w = walk(d)
    ok = feasible and bool((w[1:] >= lo - 0.02).all() and (w[1:] <= hi + 0.03).all() and w[-1] >= end - 0.02)

    def play(x):
        s, dd, heat = om._walk_inputs(opt, space, x, pmax)
        r = PLAYED(opt, *a[:4], s, dd, heat)
        return float(r.objective_value), float(r.dhw_breach_cost)

    def cost(x):
        return float(np.sum(price * x) * DT)
    pb, pa = play(dhw), play(d)
    return dict(ok=ok, ship=cost(dhw), dp=cost(d), gain=cost(dhw) - cost(d), gain_play=pb[0] - pa[0], breach=[pb[1], pa[1]],
                kwh=[float(dhw.sum() * DT), float(d.sum() * DT)], end=[float(base[-1]), float(w[-1])],
                gaps=float(np.sum(np.maximum(0, req - base[1:] - .05))), steps=[int((dhw > 0).sum()), int((d > 0).sum())],
                step0=[float(dhw[0]), float(d[0])], space0=float(space[0]), before=np.round(dhw, 3).tolist(), after=np.round(d, 3).tolist())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cells", default="")
    ap.add_argument("--floor-power", type=float)
    ap.add_argument("--close-shortfall", action="store_true", help="only cells raw_dp/ shows short; ok = a plan meeting the whole requirement exists")
    a = ap.parse_args()
    if a.floor_power is not None:
        cells_mod.PLANTS = {k: ({**c, "heat_pump_min_power": a.floor_power}, s) for k, (c, s) in cells_mod.PLANTS.items()}
    ids = a.cells.split(",") if a.cells else [c for c in subprocess.run(
        [sys.executable, "tools/audit/enumerate.py", "d0-grid"], capture_output=True, text=True, check=True).stdout.split() if "/dhw/" in c]
    if a.close_shortfall:
        STRICT[0] = True
        short = {q["cell"] for f in glob.glob("dev/audit/rounds/round13/D0/s1/raw_dp/*.jsonl") for q in map(json.loads, open(f)) if q.get("gaps", 0) > 0}
        ids = [c for c in ids if c in short]
    i, m = map(int, a.shard.split("/"))
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"d{i}of{m}.jsonl")
    done = {json.loads(x)["cell"] for x in open(path)} if os.path.exists(path) else set()
    with open(path, "a") as fh:
        for j in np.random.default_rng(0).permutation(len(ids))[i::m]:
            if ids[j] in done:
                continue
            try:
                opt, inp, p, args, st = solve(ids[j])
                row = dict(cell=ids[j], cost=float(p.predicted_cost), **dp(opt, inp, args, st))
            except Exception:
                row = dict(cell=ids[j], error=traceback.format_exc()[-600:])
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            if a.cells and "error" not in row:
                print(f"RESULT dhw_gain[{ids[j]}]={row['gain']:.4f} SEK (parity_ok={row['ok']}, shipped hot-water bill {row['ship']:.3f}, plan bill {row['cost']:.3f})")
                print(f"RESULT shipped_shortfall[{ids[j]}]={row['gaps']:.4f} K (priced {row['breach'][0]:.1f}; the DP plan's {row['breach'][1]:.1f})")

    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swapins()}")


if __name__ == "__main__":
    main()
