"""D1.M5 finding D1-s3-87: thermal_learning._stored_learner mutates live state before validating sample count and logs INFO on refused NaN.

Metric: count of 4 corrupt payloads where _stored_learner either mutates state while returning None (3 payloads that survive QuarantiningStore._sanitize) or logs INFO Loaded learned <key> nan and returns a count when @_refuses_non_finite rejected the write (1 direct-call payload).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_stored_learner.py
Expected: RESULT defect_count=4 count | RESULT survives_sanitize_mutations=3 count (tolerance: exact)
Perturbation: --perturb validates finiteness and _storable_sample_count before calling apply(); counts drop to 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import logging
import math
import sys
import time
from pathlib import Path
from typing import Any, Callable, Mapping
from unittest.mock import patch

sys.path.insert(0, "custom_components")
from heatpump_optimizer import store, thermal_learning


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _fixed_stored_learner(stored: Mapping[str, Any], key: str | None, samples: str, apply: Callable[[float], None]) -> int | None:
    if key is None or (value := stored.get(key)) is None:
        return None
    try:
        parsed = float(value)
        if not math.isfinite(parsed):
            return None
        count = thermal_learning._storable_sample_count(stored.get(samples, 0))
    except (TypeError, ValueError, OverflowError):
        return None
    apply(parsed)
    return count


def _run_cases(perturb: bool) -> tuple[int, int]:
    state = {"cop_scale": 1.0}

    @thermal_learning._refuses_non_finite
    def _apply(_self: object, val: float) -> None:
        state["cop_scale"] = val

    records: list[tuple[str, str]] = []

    class _Cap(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append((record.levelname, record.getMessage()))

    handler = _Cap()
    loggers = [logging.getLogger("heatpump_optimizer.thermal_learning"), logging.getLogger("custom_components.heatpump_optimizer.thermal_learning")]
    for lg in loggers:
        lg.addHandler(handler)
        lg.setLevel(logging.DEBUG)

    defects = 0
    survives_mutations = 0
    ctx = patch.object(thermal_learning, "_stored_learner", _fixed_stored_learner) if perturb else patch.object(thermal_learning, "_noop_sl", None, create=True)
    try:
        with ctx:
            for payload in (
                {"cop_scale": 1.25, "cop_samples": "bad"},
                {"cop_scale": 1.35, "cop_samples": 10**12},
                {"cop_scale": 1.45, "cop_samples": "3.5"},
            ):
                assert store._sanitize(payload) == payload
                state["cop_scale"] = 1.0
                records.clear()
                ret = thermal_learning._stored_learner(payload, "cop_scale", "cop_samples", lambda v: _apply(None, v))
                if ret is None and state["cop_scale"] != 1.0:
                    defects += 1
                    survives_mutations += 1

            nan_payload = {"cop_scale": "nan", "cop_samples": 5}
            state["cop_scale"] = 1.0
            records.clear()
            ret = thermal_learning._stored_learner(nan_payload, "cop_scale", "cop_samples", lambda v: _apply(None, v))
            if ret is not None and state["cop_scale"] == 1.0 and any(lvl == "INFO" and "nan" in msg.lower() for lvl, msg in records):
                defects += 1
    finally:
        for lg in loggers:
            lg.removeHandler(handler)
    return defects, survives_mutations


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    defects, survives_mutations = _run_cases(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT defect_count={defects} count")
    print(f"RESULT survives_sanitize_mutations={survives_mutations} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
