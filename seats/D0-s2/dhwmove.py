"""D0.M4 hot-water placement race (round 13, D0-s2): the part race.py's seeds cannot reach, the planner's DHW schedule.

METRIC gap_sek = V(shipped space, hot water) - V(after greedy moves of whole hot-water steps to cheaper steps), V =
  `optimizer._played_plan`'s objective_value + dhw_breach_cost with the solve's own objective, requirement and draws. The
  space plan is not touched. A move takes one step's hot-water draw, whole, to a cheaper step (added to what is there, within
  max power), so no level falls under the minimum. Admitted only if the breach does not rise, no step falls more than 0.05 K
  (`dhw_charges.SHORTFALL_K`) further under the planner's own requirement, the tank ends at most 0.1 K colder and never gets
  hotter than its set-point (or production's own maximum), and the degree-hours outside the band rise by at most 0.02.
COMMAND: python3 dev/audit/rounds/round13/D0/s2/dhwmove.py --cells C1,C2 | --shard I/N [--out FILE] [--price flat]
  (export root, PYTHONPATH=tests/hastub); the universe is the grid's winter `dhw` cells, 600, and with --price flat its null
INSTRUMENTED heatpump_optimizer.optimizer:_played_plan (captured from HeatPumpOptimizer.optimize)
PERTURBATION --perturb pinned: no move is tried; every gap must read 0.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894  MACHINE cloud container, 4 vCPU x86_64, Linux 6.18
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, sys, time  # noqa: E401,E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unittest import mock  # noqa: E402
import numpy as np  # noqa: E402
import race, racelib as R  # noqa: E401,E402


def outside(opt, h, walk):
    zones = (walk[2], walk[3]) if opt.model.params.two_zone_enabled else (walk[0],)
    lo, hi = np.asarray(h.temp_min_bounds, float), np.asarray(h.temp_max_bounds, float)
    return sum(float(np.maximum(0, lo - np.asarray(z)[1:]).sum() + np.maximum(0, np.asarray(z)[1:] - hi).sum()) for z in zones) * R.DT


def climb(cell, price, perturb):
    return {"cell": cell, "price": price or cell.split("/")[0], **exchange(*R.problem(cell, price), perturb)}


def exchange(opt, inp, perturb="", rounds=12):
    """Solve, then move hot-water steps: the row, with the solved result under `r` popped by callers that keep rows."""
    calls, real = [], R.om._played_plan

    def spy(o, h, objective, weather, draws, space, dhw, heat, whole=True):
        out = real(o, h, objective, weather, draws, space, dhw, heat, whole)
        calls.append((o, h, objective, weather, draws, np.array(space), np.array(dhw), np.array(heat), out))
        return out
    with mock.patch.object(R.om, "_played_plan", spy):
        r = opt.optimize(inputs=inp)
    s, d = R.plan_of(r)
    hit = [c for c in calls if np.allclose(c[5], s, atol=1e-6) and np.allclose(c[6], d, atol=1e-6)]
    if not hit:
        return dict(r=r, skipped="shipped plan was not played as shipped")
    o, h, objective, weather, draws, s, d, heat, out = hit[-1]
    if not np.allclose(heat, s, atol=1e-6):
        return dict(r=r, skipped="walk heat differs from space power")

    req = np.asarray(o._dhw_requirement, float)

    def play(s_, d_):
        q = real(o, h, objective, weather, draws, s_, d_, s_)
        t = np.asarray(q.walk[4], float)
        return (q.objective_value + q.dhw_breach_cost, q.dhw_breach_cost, float(t[-1]), outside(o, h, q.walk), float(t.max()),
                float(np.maximum(0.0, req - t[1:]).max()))
    base = best = play(s, d)
    pmax, p, S, D, evals = o.model.params.max_electrical_power, np.asarray(h.prices, float), s.copy(), d.copy(), 0
    cap = max(base[4], float(o.model.params.dhw_tank_setpoint)) + 0.05
    for _ in range(rounds):
        moves = sorted(((p[i] - p[j]) * D[i], i, j) for i in np.flatnonzero(D > 1e-6) for j in range(D.size)
                       if p[j] < p[i] - 1e-9 and D[j] + D[i] + S[j] <= pmax + 1e-9)[::-1]
        for _gain, i, j in moves:
            if perturb == "pinned":
                break
            d2 = D.copy()
            d2[j] += D[i]
            d2[i] = 0.0
            evals += 1
            v = play(S, d2)
            if (v[0] < best[0] - 0.01 and v[1] <= base[1] + 1e-6 and v[2] >= base[2] - 0.1 and v[3] <= base[3] + 0.02
                    and v[4] <= cap and v[5] <= base[5] + 0.05):
                best, D = v, d2
                break
        else:
            break
    e = lambda a, b: float(np.sum((a + b) * p) * R.DT)  # noqa: E731
    return dict(r=r, gap_sek=base[0] - best[0], V=base[0], energy=e(s, d), dE=e(s, d) - e(S, D),
                breach=base[1], step0=bool(abs(s[0] - S[0]) + abs(d[0] - D[0]) > 0.05), evals=evals,
                s=np.round(s, 4).tolist(), d=np.round(d, 4).tolist(), S=np.round(S, 4).tolist(), D=np.round(D, 4).tolist())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells"); ap.add_argument("--shard", default="0/1"); ap.add_argument("--out"); ap.add_argument("--price")
    ap.add_argument("--perturb", default="")
    a = ap.parse_args()
    t0 = (time.process_time(), time.thread_time())
    if a.cells:
        cells = a.cells.split(",")
    else:
        i, n = map(int, a.shard.split("/"))
        cells = [c for c in race.universe("winter") if c.split("/")[3] == "dhw"]
        if a.price:
            cells = [c for c in cells if c.startswith("winter_typical/")]  # one null per non-price cell
        cells = [cells[j] for j in np.random.default_rng(1).permutation(len(cells))][i::n]
    done = {json.loads(x)["cell"] for x in open(a.out)} if a.out and os.path.exists(a.out) else set()
    for c in cells:
        if c in done:
            continue
        t = time.process_time()
        try:
            r = climb(c, a.price, a.perturb)
            r.pop("r", None)
        except Exception as e:  # noqa: BLE001
            r = dict(cell=c, error=f"{type(e).__name__}: {e}")
        r["cpu"] = time.process_time() - t
        print(f"RESULT dhw_gap[{c}]={r['gap_sek']:.4f} SEK dE={r['dE']:.3f} of {r['energy']:.1f} step0={r['step0']} evals={r['evals']} cpu={r['cpu']:.0f}"
              if "gap_sek" in r else f"NOTE {c} {r.get('skipped') or r.get('error')}", flush=True)
        if a.out:
            with open(a.out, "a") as f:
                f.write(json.dumps(r) + "\n")
    R.footer(t0)


if __name__ == "__main__":
    main()
