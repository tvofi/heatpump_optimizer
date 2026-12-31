#!/usr/bin/env python3
"""D12.M5 complete golden null-control harness (all 6 coordinator_scenarios + all 50 SCENARIOS).

Enumerates and executes every golden coordinator scenario (including
coord_all_features) and every golden plan scenario in tests/golden.py,
checking coordinator payload keys/finiteness and golden.assert_invariants.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/d12_s3_m5_all_scenarios.py
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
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

import argparse
import concurrent.futures
import math
import resource
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

from tests import golden  # noqa: E402


def _walk_nonfinite(obj: Any, path: str, found: list[str]) -> None:
    if isinstance(obj, float):
        if not math.isfinite(obj):
            found.append(f"{path}={obj}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _walk_nonfinite(v, f"{path}.{k}", found)
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            _walk_nonfinite(v, f"{path}[{i}]", found)


def _run_golden_scenario(name: str) -> tuple[str, bool, str]:
    try:
        spec = golden.SCENARIOS[name]
        payload = golden.capture(name, spec)
        params = golden.make(**spec)["optimizer"].model.params
        golden.assert_invariants(name, payload, params)
        return name, True, "ok"
    except Exception as exc:
        return name, False, f"{type(exc).__name__}:{exc}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)

    coord_scens = golden.coordinator_scenarios()
    coord_names = sorted(coord_scens)
    gold_names = sorted(golden.SCENARIOS)

    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d12_m5_")) / "results.tsv"
    coord_ok = coord_fail = gold_ok = gold_fail = 0
    fails: list[str] = []

    with out_path.open("w", encoding="utf-8") as fh:
        for name in coord_names:
            try:
                out = golden._capture_coordinator(coord_scens[name])
                nf: list[str] = []
                _walk_nonfinite(out.get("sensors"), "sensors", nf)
                ok = isinstance(out, dict) and "data" in out and "sensors" in out and not nf
                det = f"sensors={len(out.get('sensors', {}))}|nf={len(nf)}"
            except Exception as exc:
                ok = False
                det = f"{type(exc).__name__}:{exc}"
            fh.write(f"coord:{name}\t{'PASS' if ok else 'FAIL'}\t{det}\n")
            fh.flush()
            if ok:
                coord_ok += 1
            else:
                coord_fail += 1
                fails.append(f"coord:{name}: {det}")

        with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            for name, ok, det in pool.map(_run_golden_scenario, gold_names):
                fh.write(f"golden:{name}\t{'PASS' if ok else 'FAIL'}\t{det}\n")
                fh.flush()
                if ok:
                    gold_ok += 1
                else:
                    gold_fail += 1
                    fails.append(f"golden:{name}: {det}")

    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    for f in fails:
        print(f"FAIL {f}")
    print(f"RESULT coord_total={len(coord_names)} count")
    print(f"RESULT coord_passed={coord_ok} count")
    print(f"RESULT coord_failed={coord_fail} count")
    print(f"RESULT golden_total={len(gold_names)} count")
    print(f"RESULT golden_passed={gold_ok} count")
    print(f"RESULT golden_failed={gold_fail} count")
    print(f"RESULT m5_total={len(coord_names) + len(gold_names)} count")
    print(f"RESULT m5_examined={coord_ok + coord_fail + gold_ok + gold_fail} count")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
