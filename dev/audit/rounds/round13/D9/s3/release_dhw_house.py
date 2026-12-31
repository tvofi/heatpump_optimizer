"""D9.M2 (second half): the prior-release comparison on the DHW-only replayed house.

Metric: `rc` = exit status of tools/replay/release_speed.py:child on
tests/replay/synthetic-dhw-only.json (the body of its --one run, 0 = measured);
`solves` = optimizer:HeatPumpOptimizer.optimize calls completed in that same replay;
`evals` = scipy nfev+njev through optimizer:_scoped_minimize. rc=1 with solves>0 is
a house whose solves ran and were timed and which the tool reports as "no solve was
seen". `steps` and `solve_over_ref` compare the trees on what the house does spend.

Command (from the export root; REFs are checked out under $TMPDIR and removed):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/release_dhw_house.py [--meter-steps] [REF ...]
Expected at the baseline: rc=1 solves=48 evals=0 (exact).
Instrumented symbols: release_speed:child, optimizer:HeatPumpOptimizer.optimize,
optimizer:_scoped_minimize, thermal_model:ThermalModel.simulate_dhw_step.
Perturbation: --meter-steps lets the tool's evaluation counter also see the solve's
simulate_dhw_step calls (in memory): rc goes 1 -> 0, nothing else changes.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux microVM.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
HOUSE = ROOT / "tests" / "replay" / "synthetic-dhw-only.json"


def one(tree: Path, metered: bool) -> None:
    sys.path.insert(0, str(ROOT / "tools" / "replay"))
    os.chdir(tree)
    sys.path[:0] = [str(tree / p) for p in ("tests", "custom_components", "tests/hastub")]
    import release_speed
    import stress
    from heatpump_optimizer import optimizer as om
    from heatpump_optimizer.thermal_model import ThermalModel

    seen = {"solves": 0, "evals": 0, "steps": 0}
    ms, refs = [], []
    solve, dhw, minimize = om.HeatPumpOptimizer.optimize, ThermalModel.simulate_dhw_step, om._scoped_minimize

    def counted(*a, **k):
        before, t0 = stress.reference_solve()[1], time.process_time()
        out = solve(*a, **k)
        ms.append((time.process_time() - t0) * 1000.0)
        refs.append((before + stress.reference_solve()[1]) / 2.0)
        seen["solves"] += 1
        if metered:
            # The perturbation: the tool's own counter sits on this symbol.
            class _Work:
                nfev, njev = seen["steps"], 0
            keep = om._scoped_minimize.__closure__
            for cell in keep or ():
                if isinstance(cell.cell_contents, list):
                    cell.cell_contents[0] += _Work.nfev
        return out

    def step(*a, **k):
        seen["steps"] += 1
        return dhw(*a, **k)

    def scipy_run(*a, **k):
        res = minimize(*a, **k)
        seen["evals"] += int(getattr(res, "nfev", 0) or 0) + int(getattr(res, "njev", 0) or 0)
        return res

    om.HeatPumpOptimizer.optimize = counted
    om._scoped_minimize = scipy_run
    ThermalModel.simulate_dhw_step = step
    rc, note = 0, ""
    try:
        release_speed.child(tree, HOUSE, 1.0)
    except SystemExit as exc:  # what the interpreter turns into status 1
        rc, note = 1, str(exc)
    print("ONE " + json.dumps({**seen, "rc": rc, "note": note, "ms": sum(ms),
                               "ref": statistics.median(refs)}))


def run(tree: Path, metered: bool) -> dict:
    env = {**os.environ, "HASTUB_TZ": "Europe/Stockholm"}
    env.pop("PYTHONPATH", None)
    p = subprocess.run([sys.executable, os.path.abspath(__file__), "--one", str(tree), str(int(metered))],
                       capture_output=True, text=True, env=env, cwd=ROOT)
    line = next((x for x in p.stdout.splitlines() if x.startswith("ONE ")), None)
    if line is None:
        raise SystemExit(p.stderr[-800:])
    return json.loads(line[4:])


def main() -> None:
    if sys.argv[1:2] == ["--one"]:
        return one(Path(sys.argv[2]), sys.argv[3] == "1")
    metered = "--meter-steps" in sys.argv
    refs = [a for a in sys.argv[1:] if not a.startswith("--")]
    r = run(ROOT, metered)
    print(f"RESULT rc[baseline]={r['rc']} status solves={r['solves']} evals={r['evals']} "
          f"steps={r['steps']} note={r['note']!r}")
    with tempfile.TemporaryDirectory() as tmp:
        trees = {"baseline": ROOT}
        try:
            for ref in refs:
                trees[ref] = Path(tmp) / ref.replace("/", "_")
                subprocess.run(["git", "worktree", "add", "-q", "--detach", str(trees[ref]), ref], check=True)
            rows = {t: [] for t in trees}
            for _ in range(5 if refs else 0):  # alternating, on one host
                for t, where in trees.items():
                    rows[t].append(run(where, metered))
            for t, rr in rows.items():
                if rr:
                    ratio = [x["ms"] / x["ref"] for x in rr]
                    print(f"RESULT house[{t}] rc={rr[0]['rc']} solves={rr[0]['solves']} evals={rr[0]['evals']} "
                          f"steps={sorted({x['steps'] for x in rr})} solve_over_ref median={statistics.median(ratio):.1f} "
                          f"[{min(ratio):.1f}..{max(ratio):.1f}] ratio")
        finally:
            for ref in refs:
                subprocess.run(["git", "worktree", "remove", "--force", str(trees[ref])], capture_output=True)
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
