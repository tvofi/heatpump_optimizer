#!/usr/bin/env python3
# Metric: D3.M5 resource-use metrics across D3-s1 closure scripts (recorded seconds, static solve/check counts, closure width over direct name-mentions)
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1-twin/d3_m5_resources.py
# Expected: s1_closure_scripts=40 total_recorded_s=18067.1 (exact from tests/closures.json + tests/closures_recorded/)
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 4-vCPU container (Python 3.14.7)
# Perturbation: --perturb-drop-script tests/arch_score.py (drops arch_score.py from analysis; total_recorded_s falls by 749.7s)
from __future__ import annotations

import argparse
import ast
import json
import os
import resource
import time
from pathlib import Path

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

S1_FILES = (
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/coordinator.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/dhw_planner.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/optimizer.py",
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/process_worker.py",
    "custom_components/heatpump_optimizer/sysid.py",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
)

SOLVE_NAMES = {
    "optimize",
    "optimize_schedule",
    "run_rolling",
    "build_case",
    "evaluate",
    "capture",
    "solve_with_dhw",
    "_capture_coordinator",
}
ASSERT_CALLS = {"check", "assert_invariants", "expect", "verify", "check_eq", "check_close"}


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except Exception:
        return -1


def _ast_counts(path: Path) -> tuple[int, int, int, int]:
    src = path.read_text(encoding="utf-8", errors="replace")
    loc = len(src.splitlines())
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return loc, 0, 0, 0
    asserts = 0
    checks = 0
    solves = 0
    for n in ast.walk(tree):
        if isinstance(n, ast.Assert):
            asserts += 1
        elif isinstance(n, ast.Call):
            fn = n.func
            name = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else "")
            if name in ASSERT_CALLS or (isinstance(fn, ast.Attribute) and name in ("record", "assert_")):
                checks += 1
            if name in SOLVE_NAMES:
                solves += 1
    return loc, asserts, checks, solves


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb-drop-script", default=None)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()

    p0 = time.process_time()
    t0 = time.thread_time()

    closures = json.loads(Path("tests/closures.json").read_text())["closures"]
    s1_set = set(S1_FILES)
    scripts = sorted({s for s, fs in closures.items() if any(f in s1_set for f in fs)})
    if args.perturb_drop_script:
        scripts = [s for s in scripts if s != args.perturb_drop_script]

    rows = []
    total_rec_s = 0.0
    low_ratio_scripts = []
    for sp in scripts:
        rec_p = Path("tests/closures_recorded") / f"{sp}.json"
        rec_s = float(json.loads(rec_p.read_text()).get("seconds", 0.0)) if rec_p.is_file() else 0.0
        rec_rc = int(json.loads(rec_p.read_text()).get("rc", -1)) if rec_p.is_file() else -1
        total_rec_s += rec_s
        p = Path(sp)
        loc, asserts, checks, solves = _ast_counts(p) if (p.is_file() and p.suffix == ".py") else (0, 0, 0, 0)
        chk_per_solve = round((asserts + checks) / solves, 2) if solves > 0 else None
        if solves >= 4 and chk_per_solve is not None and chk_per_solve <= 4.0:
            low_ratio_scripts.append(sp)
        rows.append({
            "script": sp,
            "recorded_s": rec_s,
            "recorded_rc": rec_rc,
            "loc": loc,
            "assert_stmts": asserts,
            "check_calls": checks,
            "solve_calls": solves,
            "checks_per_solve": chk_per_solve,
        })

    # Per-file closure width & direct mention comparison
    file_summary = []
    for rel in S1_FILES:
        stem = Path(rel).stem
        in_cl = [s for s in scripts if rel in closures.get(s, ())]
        direct = []
        for s in in_cl:
            p = Path(s)
            if p.is_file() and stem in p.read_text(encoding="utf-8", errors="replace"):
                direct.append(s)
        rec_sum = sum(r["recorded_s"] for r in rows if r["script"] in in_cl)
        file_summary.append({
            "file": rel,
            "closure_scripts": len(in_cl),
            "direct_mention_scripts": len(direct),
            "closure_recorded_s": round(rec_sum, 1),
        })

    dp = time.process_time() - p0
    dt = time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    load1 = os.getloadavg()[0]

    print(f"RESULT s1_closure_scripts={len(scripts)} count")
    print(f"RESULT total_recorded_s={total_rec_s:.1f} s")
    print(f"RESULT low_check_per_solve_scripts={len(low_ratio_scripts)} count")
    print(f"RESULT arch_score_recorded_s={next((r['recorded_s'] for r in rows if r['script']=='tests/arch_score.py'), 0.0):.1f} s")
    print(f"RESULT env_drift_recorded_s={next((r['recorded_s'] for r in rows if r['script']=='tests/env_drift.py'), 0.0):.1f} s")
    print(f"RESULT batchmath_closure_scripts={next(x['closure_scripts'] for x in file_summary if x['file'].endswith('/batchmath.py'))} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps({
            "scripts": sorted(rows, key=lambda r: r["recorded_s"], reverse=True),
            "low_check_per_solve_scripts": low_ratio_scripts,
            "file_summary": file_summary,
        }, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
