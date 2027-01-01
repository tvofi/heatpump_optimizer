#!/usr/bin/env python3
"""D3-s3 stale triage record: duty_legs.py:43 CONST is valid Python and killed by features_surface.py:907.

Metric: count of stale claims in duty_legs.py/@module.CONST.cb770f96.json (invalid-Python claim + wrong driver claim) (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_duty_legs_stale_triage.py
Perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_duty_legs_stale_triage.py --perturb
Expected: stale_claims=2 count (baseline); stale_claims=0 count (--perturb with updated triage text)
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container, Python 3.14.7
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import ast
import json
import sys
import time
from pathlib import Path


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return float(Path("/proc/loadavg").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return -1.0


def main() -> int:
    perturb = "--perturb" in sys.argv[1:]
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    root = Path.cwd()
    sys.path.insert(0, str(root / "tests"))
    import mutation_table as m

    inv = m.inventory(files=[root / "custom_components/heatpump_optimizer/duty_legs.py"])
    site = [s for s in inv if s["line"] == 43 and s["kind"] == "CONST"][0]
    parses_ok = True
    try:
        ast.parse(site["new"])
    except SyntaxError:
        parses_ok = False

    triage_path = root / "tests/mutation_ledger/survivor_triage/duty_legs.py/@module.CONST.cb770f96.json"
    rec = json.loads(triage_path.read_text())
    reason = rec.get("reason", "")
    if perturb:
        reason = "Killed by tests/features_surface.py:907 (`LEG_TOLERANCE_MINUTES = 2e-06`)."

    fc_has_fig = "1.5e-6" in (root / "tests/features_cycle.py").read_text()
    fs_has_fig = "1.5e-6" in (root / "tests/features_surface.py").read_text()

    stale_claims = 0
    if parses_ok and "2e-06e-6" in reason:
        stale_claims += 1
        print("STALE claim=unparsable_mutant triage cites 2e-06e-6 but inventory emits valid Python:", site["new"])
    if ("tests/features_cycle.py" in reason) and (not fc_has_fig) and fs_has_fig:
        stale_claims += 1
        print("STALE claim=wrong_driver triage cites tests/features_cycle.py; 1.5e-6 lives in tests/features_surface.py")

    dt_cpu = time.process_time() - t_cpu0
    dt_thr = max(time.thread_time() - t_thr0, 1e-9)
    print(f"RESULT mutant_parses={int(parses_ok)} count")
    print(f"RESULT stale_claims={stale_claims} count")
    print(f"RESULT thread_factor={dt_cpu / dt_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
