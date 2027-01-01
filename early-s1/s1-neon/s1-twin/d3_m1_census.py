#!/usr/bin/env python3
# Metric: D3-s1 mutation inventory counts by state and suspect non-behavioral killed_by driver counts at baseline
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1-twin/d3_m1_census.py
# Expected: total_s1=3270 killed=3053 triaged=184 debt_s1=33 unrecorded=0 (exact)
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 4-vCPU container (Python 3.14.7)
# Perturbation: --perturb-drop-file custom_components/heatpump_optimizer/sysid.py (drops sysid.py from D3-s1; total_s1 drops by 440)
from __future__ import annotations

import argparse
import collections
import json
import os
import resource
import sys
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

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tests"))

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

NON_BEHAVIORAL_DRIVERS = (
    "tests/typing_ruler.py",
    "tests/structure.py",
    "tests/harness_headers.py",
)


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except Exception:
        return -1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb-drop-file", default=None)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()

    p0 = time.process_time()
    t0 = time.thread_time()

    import mutation_table as m  # noqa: PLC0415

    budgets = m.load_budgets()
    inv = m.inventory()
    kb = budgets.get("killed_by", {})
    tr = budgets.get("survivor_triage", {})
    sv = m.load_survivors()

    active = set(S1_FILES)
    if args.perturb_drop_file:
        active.discard(args.perturb_drop_file)

    states: collections.Counter[str] = collections.Counter()
    by_driver: collections.Counter[str] = collections.Counter()
    non_beh = 0
    non_beh_by_driver: collections.Counter[str] = collections.Counter()
    by_file: dict[str, collections.Counter[str]] = {f: collections.Counter() for f in sorted(active)}

    for s in inv:
        f = s["file"]
        if f not in active:
            continue
        a = s["anchor"]
        if m.disposition_matches(kb.get(a), s):
            st = "killed"
            drv = str(kb[a].get("killed_by", "?"))
            by_driver[drv] += 1
            if drv in NON_BEHAVIORAL_DRIVERS:
                non_beh += 1
                non_beh_by_driver[drv] += 1
        elif m.disposition_matches(tr.get(a), s):
            st = "triaged"
            if tr[a].get("verdict") == "gap" and str(tr[a].get("owner", "")).startswith("debt:D3-"):
                st = str(tr[a]["owner"])
        else:
            st = "unrecorded"
            if (sv.get(a) or {}).get("old") == s["old"] and str((sv.get(a) or {}).get("owner", "")).startswith("debt:D3-"):
                st = str(sv[a]["owner"])
        states[st] += 1
        by_file[f][st] += 1
        by_file[f]["total"] += 1

    dp = time.process_time() - p0
    dt = time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    load1 = os.getloadavg()[0]

    total = sum(states.values())
    print(f"RESULT total_all={len(inv)} sites")
    print(f"RESULT total_s1={total} sites")
    print(f"RESULT killed={states['killed']} sites")
    print(f"RESULT triaged={states['triaged']} sites")
    print(f"RESULT debt_s1={states['debt:D3-s1']} sites")
    print(f"RESULT unrecorded={states['unrecorded']} sites")
    print(f"RESULT non_behavioral_killed_by={non_beh} sites")
    for drv in NON_BEHAVIORAL_DRIVERS:
        key = Path(drv).stem
        print(f"RESULT kb_{key}={non_beh_by_driver[drv]} sites")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps({
            "total_all": len(inv),
            "total_s1": total,
            "states": dict(states),
            "by_driver": dict(by_driver.most_common()),
            "by_file": {k: dict(v) for k, v in by_file.items()},
        }, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
