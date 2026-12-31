"""D1.M6 harness (D1-s3-73): JSON 1e999 overflows past parse_constant and leaks inf into RefusedSuggestion.value.

Metric: count of non-finite refused values returned by parse_setup_answer / handle_suggest_settings shape that fail json.dumps(allow_nan=False).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m6_assistant_inf.py
Expected: RESULT nonfinite_refused_count=2 count (tolerance: exact)
Perturbation: --perturb patches assistant._shown_value to sanitize non-finite floats (drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import json
import math
import sys
import time
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, "custom_components")
from heatpump_optimizer import assistant

PAYLOADS = [
    ("pos_overflow", '{"format":"hpo-suggest/1","items":[{"key":"min_temp","value":1e999,"reason":"r"}]}'),
    ("neg_overflow", '{"format":"hpo-suggest/1","items":[{"key":"min_temp","value":-1e999,"reason":"r"}]}'),
    ("literal_nan", '{"format":"hpo-suggest/1","items":[{"key":"min_temp","value":NaN,"reason":"r"}]}'),
]


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run(perturb: bool) -> int:
    orig_shown = assistant._shown_value

    def _safe_shown(val: object) -> object:
        if isinstance(val, float) and not math.isfinite(val):
            return "float"
        return orig_shown(val)

    ctx = patch.object(assistant, "_shown_value", _safe_shown) if perturb else patch.dict(os.environ, {})
    bad = 0
    with ctx:
        for label, raw in PAYLOADS:
            parsed = assistant.parse_setup_answer(raw)
            for ref in parsed.refused:
                try:
                    json.dumps({"key": ref.key, "value": ref.value}, allow_nan=False)
                except ValueError:
                    bad += 1
                    print(f"NONFINITE {label} value={ref.value!r}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    bad = _run(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT tested_payloads={len(PAYLOADS)} count")
    print(f"RESULT nonfinite_refused_count={bad} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
