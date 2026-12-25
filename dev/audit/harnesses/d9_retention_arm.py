#!/usr/bin/env python3
"""#4594: does tests/stress.py's memory pass see bytes a solve retains?

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub \\
        python3 dev/audit/harnesses/d9_retention_arm.py

Run from the repository root. The finding's own harness (round-12 D9-k3
`mem/retain.py`) reads the one-solve `--memory-probe`, which the fix leaves
alone and which stays blind to a 2 KiB/solve leak at both ends. This is the
companion applying the tree's own rule to the same inputs: it launches the
gate's retention probe (`stress.retention_readings`, the `--memory-retain`
subprocess) on summer/1z/space with the finding's perturbation injected
into the probe process through a sitecustomize hook --
`HeatPumpOptimizer.optimize` wrapped to append bytes(N) to a module list --
and judges each slope with `stress.retention_over_budget`, the verdict the
memory pass calls. Arms run in parallel processes; bytes are contention-free.

Arms: null (N = 0, the null control), leak2k (N = 2048, the finding's
perturbation), pos1m (N = 1 MiB, positive control). Per arm it prints
  RESULT <arm>_slope_b=<B/solve>  RESULT <arm>_verdict=pass|over
  RESULT <arm>_optimize_calls=<count in the probe process>
and RESULT arm_present=0 where the tree has no retention arm (the baseline).

Measured at prework/r12/4594 (base origin/main 346ae68de9), cloud seat,
4 vCPU Linux, one draw: null 16.2 pass, leak2k 2119.0 over, pos1m
1048661.7 over, 470 optimize() calls per arm; budget 199.5 B/solve. At
346ae68de9: arm_present=0. Wall 131 s.
"""
from __future__ import annotations

import concurrent.futures
import contextlib
import io
import os
import shutil
import sys
import tempfile

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

SCENARIO = "summer/1z/space"
ARMS = (("null", 0), ("leak2k", 2048), ("pos1m", 1024 * 1024))

HOOK = r'''
import atexit, json, os, sys
_leak = int(os.environ.get("HPO_4594_LEAK_BYTES", "0"))
if "--memory-retain" in sys.argv:
    from heatpump_optimizer import optimizer as _om
    _held = []
    _orig = _om.HeatPumpOptimizer.optimize
    def _wrapped(self, *a, **k):
        if _leak:
            _held.append(bytes(_leak))
        return _orig(self, *a, **k)
    _om.HeatPumpOptimizer.optimize = _wrapped
'''


def _import_stress():
    argv = sys.argv
    sys.argv = [argv[0]]
    for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
        if part not in sys.path:
            sys.path.insert(0, part)
    with contextlib.redirect_stdout(io.StringIO()):
        import stress
    sys.argv = argv
    return stress


def main() -> int:
    stress = _import_stress()
    if not hasattr(stress, "retention_readings"):
        print("RESULT arm_present=0")
        return 0
    print("RESULT arm_present=1")
    combo = next(c for c in stress.sweep_combinations() if c["label"] == SCENARIO)
    spec = {k: v for k, v in combo.items() if k != "label"}
    tmp = tempfile.mkdtemp(prefix="hpo4594-")
    try:
        with open(os.path.join(tmp, "sitecustomize.py"), "w") as fh:
            fh.write(HOOK)

        def run(arm):
            name, leak = arm
            env = stress._memory_probe_env()
            env["PYTHONPATH"] = tmp + os.pathsep + env["PYTHONPATH"]
            env["HPO_4594_LEAK_BYTES"] = str(leak)
            return name, stress.retention_readings(spec, env)

        with concurrent.futures.ThreadPoolExecutor(len(ARMS)) as pool:
            results = list(pool.map(run, ARMS))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for name, r in results:
        verdict = "over" if stress.retention_over_budget(r["slope_b"]) else "pass"
        print(f"RESULT {name}_slope_b={r['slope_b']:.1f}")
        print(f"RESULT {name}_verdict={verdict}")
        print(f"RESULT {name}_optimize_calls={r['optimize_calls']}")
    print(f"RESULT budget_b_per_solve={stress.RETAIN_BUDGET_B_PER_SOLVE:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
