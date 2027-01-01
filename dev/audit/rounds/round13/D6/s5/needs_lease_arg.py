#!/usr/bin/env python3
"""metric: gate scripts for which `gate_lock.py needs-lease <script>`, as dev/README.md and gate-scoping.md word it,
answers other than the gate's own call, which passes a file LISTING that script
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/needs_lease_arg.py [--perturb]
expected: RESULT wrong_answers as committed in RESULTS.txt, exact; --perturb (needs_lease takes the name itself): 0
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, linux x86_64"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
os.chdir(ROOT); sys.path[:0] = [str(ROOT / "tests")]
import closure, gate_lock  # noqa: E402
real = gate_lock.needs_lease
with tempfile.TemporaryDirectory() as d:
    def listed(name):
        f = Path(d) / "scope"; f.write_text(name + "\n")
        return real(str(f))
    worded = listed if "--perturb" in sys.argv else real
    scripts = closure.test_scripts(); bad = []
    for s in scripts:
        want = listed(s)
        try: got = worded(s)
        except Exception as e: got = type(e).__name__
        if got != want: bad.append((s, got, want))
for s, g, w in bad: print(f"  {s}: answers {g!r}, the gate's call answers {w!r}")
print(f"RESULT scripts={len(scripts)} scripts")
print(f"RESULT wrong_answers={len(bad)} scripts")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "0"))
