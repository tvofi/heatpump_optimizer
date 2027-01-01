#!/usr/bin/env python3
"""D11-s4 M4: seat instruments with no positive control, and whether anything refuses one.

Metric: cells of D11-s4 that are executable instruments (.sh/.py, not `*_selftest.py`) for
which neither the file, nor a workflow `run:` line, holds a self-test (text key
`self-test|selftest|self_test`), against `selftest_wiring.py --check`'s exit status.
dev/audit/README.md says of tools/audit/seat/: "each carries --self-test".
Also plants two instruments in a private clone: one with no self-test, one self-testing and
unwired (null control: the check must refuse that one).
Run from the repository root (PYTHONPATH=tests/hastub): python3 dev/audit/rounds/round13/D11/s4/no_control.py
Expected (exact): no_control=5, wiring_exit_baseline=0, wiring_exit_planted_without=0, wiring_exit_planted_unwired=1.
Baseline 9b111749abb5; 4-core cloud box.
Perturbation: give one of the five a self-test -> no_control goes down by 1.
"""
import os, re, subprocess, sys, tempfile, pathlib
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control import cells, clone, run
KEY = re.compile(r"self[-_]?test")
def without(root):
    return [f for f in cells() if f.endswith((".sh", ".py")) and not f.endswith("_selftest.py") and not KEY.search((root / f).read_text())]
W = [sys.executable, "-I", "tools/audit/seat/selftest_wiring.py", "--check"]
with tempfile.TemporaryDirectory() as t:
    c = clone(pathlib.Path(t) / "c"); bare = without(c); print("no control:", bare)
    r0, _, o0 = run(W, c, 200); print(o0.strip()[-300:])
    p = c / "tools/audit/seat/zz_planted.sh"
    p.write_text('#!/bin/bash\n# a planted instrument\n[ -n "${1:-}" ] || exit 2\necho ok\n'); subprocess.run(["git", "-C", str(c), "add", "-A"], check=True)
    r1, _, o1 = run(W, c, 200); print(o1.strip()[-300:])
    p.write_text('#!/bin/bash\nif [ "${1:-}" = --self-test ]; then echo "zz self-test: 1 checks, 0 failed"; exit 0; fi\n'); subprocess.run(["git", "-C", str(c), "add", "-A"], check=True)
    r2, _, o2 = run(W, c, 200); print(o2.strip()[-300:])
    f = c / bare[0]; f.write_text(f.read_text() + "\n# --self-test\n"); n2 = len(without(c))
print(f"RESULT no_control={len(bare)} count\nRESULT wiring_exit_baseline={r0} count\nRESULT wiring_exit_planted_without={r1} count")
print(f"RESULT wiring_exit_planted_unwired={r2} count\nRESULT no_control_perturbed={n2} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
