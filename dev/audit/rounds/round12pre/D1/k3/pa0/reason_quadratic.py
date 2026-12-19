#!/usr/bin/env python3
"""D1-k3-pa0: an oversized `reason` costs quadratic CPU in the assistant answer parser.

Metric: growth_ratio = CPU seconds of assistant.parse_setup_answer on one accepted
  item whose reason is "[(" * 4N, over the same at "[(" * N (N=6000, i.e. 12k vs
  48k characters). Linear work gives ~4; quadratic ~16. Also the absolute CPU at
  4N (provisional, with thread_factor and load1). Key: CPU time of the production
  call; the payload is the same in both arms.
Instrumented symbols: heatpump_optimizer.assistant.parse_setup_answer ->
  parse_tuning_answer -> _validate_parsed_entry -> _sanitize_reason (regexes
  _RE_MD_IMAGE / _RE_MD_LINK run over the whole reason before the 200-char cap).
  The parser runs on the event loop (services.handle_suggest_settings,
  assistant_flow option/config-flow steps call it directly from async code).
Command (from repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/pa0/reason_quadratic.py [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (linux sandbox):
  growth_ratio ~ 12-20 (quadratic; 18.55 measured); null_growth_ratio (reason "a" * same length) ~ 3-5.
  --perturb (one line: `_sanitize_reason` caps its input to 4 * _MAX_REASON_CHARS
  before the regexes): growth_ratio ~ 1-5. Tolerance: the ratio is the gated number;
  > 8 means quadratic, < 6 linear.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import sys
import tempfile
import time
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
_TMP = tempfile.mkdtemp(prefix="pa0_reason_")
os.environ.setdefault("HPO_PLANDATA", _TMP)
_t0p, _t0t = time.process_time(), time.thread_time()

from heatpump_optimizer import assistant  # noqa: E402

PERTURB = "--perturb" in sys.argv
N = 6000
KEY = "heated_area_m2"


def _cpu(reason, reps=3):
    raw = json.dumps({"format": assistant.ANSWER_FORMAT_VERSION,
                      "items": [{"key": KEY, "value": 120, "reason": reason}]})
    best = None
    for _ in range(reps):
        t = time.process_time()
        parsed = assistant.parse_setup_answer(raw)
        dt = time.process_time() - t
        best = dt if best is None else min(best, dt)
    assert parsed.error is None and parsed.accepted, (parsed.error, parsed.refused)
    return best


def main():
    patches = []
    if PERTURB:
        real = assistant._sanitize_reason
        patches.append(mock.patch.object(
            assistant, "_sanitize_reason",
            lambda text: real(text[: 4 * assistant._MAX_REASON_CHARS])))
    for p in patches:
        p.start()
    try:
        small, big = _cpu("[(" * N), _cpu("[(" * (4 * N))
        nsmall, nbig = _cpu("a" * (2 * N)), _cpu("a" * (8 * N))
    finally:
        for p in patches:
            p.stop()
    print(f"RESULT cpu_small={small:.4f} s")
    print(f"RESULT cpu_big={big:.4f} s")
    print(f"RESULT growth_ratio={big / max(small, 1e-6):.2f} ratio")
    print(f"RESULT null_growth_ratio={nbig / max(nsmall, 1e-6):.2f} ratio")
    print(f"RESULT perturb={int(PERTURB)}")
    proc, thr = time.process_time() - _t0p, time.thread_time() - _t0t
    print(f"RESULT thread_factor={proc / thr if thr else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            swp = next((ln.split()[1] for ln in fh if ln.startswith("pswpin")), "0")
    except OSError:
        swp = "0"
    print(f"RESULT swapins={swp}")


if __name__ == "__main__":
    main()
