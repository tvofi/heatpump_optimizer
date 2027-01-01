"""D0.M4 which ingredient of race.py's `hop` arm closes a cell's gap (round 13, D0-s2).

METRIC V (race.py's) of whole solves of one cell: prod; tight (production's candidates, ftol 1e-9); best1 (production's
  candidates plus race.py's best plan, production ftol); hops1 (plus its two block swaps, production ftol); and for the
  production and best plans the hot-water cost, the hot-water steps that differ, and the first differing step.
COMMAND: python3 dev/audit/rounds/round13/D0/s2/ablate.py --cells C1,C2   (export root, PYTHONPATH=tests/hastub; needs the
  cell's row in results/race_*.jsonl)
INSTRUMENTED heatpump_optimizer.optimizer:_multi_start_minimize
PERTURBATION the arm itself: adding the seed moves V down to the race's V_best.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894  MACHINE cloud container, 4 vCPU x86_64, Linux 6.18
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, sys, time  # noqa: E401,E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import analyse, racelib as R  # noqa: E401,E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cells", required=True)
    a = ap.parse_args()
    t0 = (time.process_time(), time.thread_time())
    rows = analyse.rows()
    for c in a.cells.split(","):
        r = rows[c]; g = analyse.gap(r); A, B = r["arms"]["prod"], r["arms"][g["arm"]]
        best = np.array(B["s"]); opt, inp = R.problem(c); p = np.asarray(inp.forecast.prices, float); pm = opt.model.params.max_electrical_power
        print(f"RESULT V_prod[{c}]={A['V']:.4f} SEK\nRESULT V_best[{c}]={B['V']:.4f} SEK")
        for tag, seeds, ftol in (("tight", (), 1e-9), ("best1", [best], None), ("hops1", R.hops(best, p, pm, c), None)):
            o, i = R.problem(c)
            q = R.run(o, i, seeds, ftol)[0]
            print(f"RESULT V_{tag}[{c}]={R.value(q):.4f} SEK", flush=True)
        n = len(A["d"]); da, db, sa, sb = (np.array(x) for x in (A["d"], B["d"], A["s"], B["s"]))
        print(f"  hot water cost prod={np.sum(da * p[:n]) * R.DT:.3f} best={np.sum(db * p[:n]) * R.DT:.3f}; differs at",
              [(int(k), round(float(da[k]), 2), round(float(db[k]), 2)) for k in np.flatnonzero(np.abs(da - db) > 0.05)][:14])
        k = np.flatnonzero(np.abs(sa - sb) > 0.3)
        print(f"  space kWh prod={sa.sum() * R.DT:.2f} best={sb.sum() * R.DT:.2f}; L1={np.abs(sa - sb).sum() * R.DT:.2f} kWh; differs at",
              [(int(j), round(float(p[j]), 2), round(float(sa[j]), 1), round(float(sb[j]), 1)) for j in k][:30])
    R.footer(t0)


if __name__ == "__main__":
    main()
