"""D1.M6 harness (D1-s3-76): emitter_learning._parse_matrices coerces JSON booleans to float.

Metric: count of boolean-matrix records accepted by emitter_learning._load_learner (with count=5, scales=[0.1]).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m6_emitter_bool.py
Expected: RESULT bool_matrices_accepted=1 count (tolerance: exact)
Perturbation: --perturb patches emitter_learning._parse_matrices to reject bool leaves (drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import sys
import time
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, "custom_components")
from heatpump_optimizer import emitter_learning
from heatpump_optimizer.thermal_model import ThermalParameters


def _has_bool(obj: object) -> bool:
    if isinstance(obj, bool):
        return True
    if isinstance(obj, list):
        return any(_has_bool(x) for x in obj)
    return False


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run(perturb: bool) -> int:
    orig = emitter_learning._parse_matrices

    def _no_bool_matrices(raw: dict[str, object], n: int) -> object:
        for key in ("precision", "rhs", "prior_scales"):
            if _has_bool(raw.get(key)):
                raise ValueError(f"bool in {key}")
        return orig(raw, n)

    p = ThermalParameters.from_config({"two_zone_enabled": False})
    spec = emitter_learning.zone_specs(p)[0]
    lr = emitter_learning.EmitterLearner()
    raw = {
        "zones": {spec.zone_id: {"fingerprint": list(spec.ua_fingerprint), "count": 5}},
        "precision": [[True]],
        "rhs": [False],
        "prior_scales": [True],
        "pump_off_confirmed": True,
        "count": 5,
    }
    ctx = patch.object(emitter_learning, "_parse_matrices", _no_bool_matrices) if perturb else patch.dict(os.environ, {})
    with ctx:
        emitter_learning._load_learner(lr, raw, p)
    print(f"LOADED count={lr.count} A={lr.A.tolist()} B={lr.B.tolist()} scales={lr.scales.tolist()}")
    return 1 if lr.count == 5 else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    accepted = _run(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT bool_matrices_accepted={accepted} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
