"""tests/stress.py's own CPU ratio (solve CPU over its calibration solve, median of <n>) against its limit for chosen rows, on the BLAS kernel CI judged:
OPENBLAS_CORETYPE=SkylakeX python3 skylake_ratio.py <n> label..."""
import json, os, statistics, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(k, "1")
sys.path[:0] = [os.path.abspath(p) for p in ("tests", "tests/hastub", "custom_components")]
argv, sys.argv = sys.argv, sys.argv[:1]
import stress as S
book = json.load(open("tests/stress_budgets.json")); book = book.get("scenarios", book)
combos = {c.pop("label"): c for c in map(dict, S.sweep_combinations())}
cal = S.Calibration(S.CALIBRATION_WINDOW); cal.warm_up()
for l in argv[2:]:
    got = []
    for _ in range(int(argv[1])):
        cal.sample(); run = S.build_case(**combos[l]); got.append(run["solve_cpu_ms"] / cal.unit_ms)
    lim = 3.0 * book[l]["ratio"] if l in book else float("nan")
    m = statistics.median(got); print(f"ratio {l} median {m:.1f}x of {[round(g, 1) for g in got]} limit {lim:.1f}x {'ok' if m <= lim else 'OVER'} evals {run['solver_evals']} obj {float(run['result'].objective_value):.4f}", flush=True)
