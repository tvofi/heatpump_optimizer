#!/usr/bin/env python3
"""metric: best-of-five wall seconds of `closure.py no-copies` on the tree defect-root-cause.md's example is about (e4a388af2d^); provisional
command: HPO_GIT=<clone with history> python3 dev/audit/rounds/round13/D6/s5/nocopies_time.py
expected: under 1 s (0.7 to 1.0 on this container); RESULT under_a_second=1
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 (measures e4a388af2d^); machine: cloud container, 4 cores, linux x86_64"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import subprocess, sys, tempfile, time
with tempfile.TemporaryDirectory() as d:
    a = subprocess.Popen(["git", "-C", os.environ["HPO_GIT"], "archive", "e4a388af2d^"], stdout=subprocess.PIPE)
    subprocess.run(["tar", "xf", "-", "-C", d], stdin=a.stdout, check=True)
    ts = []
    for _ in range(5):
        t = time.time(); r = subprocess.run([sys.executable, "tests/closure.py", "no-copies"], cwd=d, capture_output=True); ts.append(time.time() - t)
        assert r.returncode == 0, r.stderr[-300:]
print(f"RESULT no_copies_best={min(ts):.2f} s (all {' '.join(f'{x:.2f}' for x in ts)})"); print(f"RESULT under_a_second={int(min(ts) < 1)} bool")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
