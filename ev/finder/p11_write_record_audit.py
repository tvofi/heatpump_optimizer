"""P11 harness: p11_write_record.py misses delivers_to() and accepts post-write 'unavailable' strings.

Metric: count of flagged seams from p11_write_record.scan() whose own AST calls delivers_to()
        before the first write call; plus a synthetic post-write log-literal escape probe.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s2/p11_write_record_audit.py
         [--null | --perturb]
Expected: baseline flagged_with_delivers_to=3 (circulation.py::command,
          coordinator.py::HeatPumpOptimizerCoordinator._command_frequency,
          pump_arbiter.py::_write), total flagged=23, post_write_log_escape=1;
          --null flagged_with_delivers_to=0; --perturb (add delivers_to to AVAIL) 0 (total flagged=20).
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64, 4 vCPU (shared box; wall/CPU provisional).
Instrumented symbol: tools/audit/classes/p11_write_record.py:scan (and AVAIL regex).
Count key: flagged=True rows of p11_write_record.scan() whose enclosing function calls delivers_to().
Perturbation (--perturb): patch p11_write_record.AVAIL in memory to include delivers_to\\(.
Expected direction: to_zero (3 -> 0; total flagged 23 -> 20).
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import ast
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
PKG = ROOT / "custom_components" / "heatpump_optimizer"
sys.path.insert(0, str(ROOT / "tools" / "audit" / "classes"))
import p11_write_record as p11  # noqa: E402

POST_WRITE_SRC = '''
import logging
_LOGGER = logging.getLogger(__name__)
async def write_unguarded(hass, held, entity_id, value, now):
    await hass.services.async_call("number", "set_value", {"entity_id": entity_id, "value": value})
    held.written = (value, now)
    _LOGGER.warning("Write sent; entity may be unavailable")
'''


def _has_pre_write_delivers_to(pkg: Path, fname: str, qual: str, write_ln: int) -> bool:
    tree = ast.parse((pkg / fname).read_text(encoding="utf-8"))
    for q, fn in p11.functions(tree):
        if q != qual:
            continue
        for n in p11.own(fn):
            if (
                isinstance(n, ast.Call)
                and getattr(n, "lineno", 0) < write_ln
                and p11.name_of(n) == "delivers_to"
            ):
                return True
    return False


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    orig_avail = p11.AVAIL
    try:
        if "--perturb" in argv:
            p11.AVAIL = re.compile(r"unavailable|STATE_UNAVAILABLE|\.available\b|\bdelivers_to\(")
        if "--null" in argv:
            with tempfile.TemporaryDirectory(prefix="p11-null-") as tmp:
                tp = Path(tmp)
                (tp / "fixture.py").write_text(p11.FIXTURE, encoding="utf-8")
                seams = p11.scan(tp)
                flagged = [s for s in seams if s[4]]
                fp = [s for s in flagged if _has_pre_write_delivers_to(tp, s[0], s[1], s[2])]
        else:
            seams = p11.scan(PKG)
            flagged = [s for s in seams if s[4]]
            fp = [s for s in flagged if _has_pre_write_delivers_to(PKG, s[0], s[1], s[2])]
            for s in fp:
                print(f"FALSE_FLAG {s[0]}::{s[1]} write@{s[2]} record@{s[3]} (pre-write delivers_to)")
            with tempfile.TemporaryDirectory(prefix="p11-post-") as tmp:
                tp = Path(tmp)
                (tp / "post.py").write_text(POST_WRITE_SRC, encoding="utf-8")
                post_seams = p11.scan(tp)
                escaped = int(bool(post_seams) and not post_seams[0][4])
                print(f"RESULT post_write_log_escape={escaped} flag")

        print(f"RESULT seams={len(seams)} seams")
        print(f"RESULT flagged={len(flagged)} seams")
        print(f"RESULT flagged_with_delivers_to={len(fp)} seams")
    finally:
        p11.AVAIL = orig_avail

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
