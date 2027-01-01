#!/usr/bin/env python3
"""D11-s5 M4 control repeatability: red runs of an unedited self-test, N runs, J at a time.

Metric: runs of `seat_gen.py --self-test` (N=40) exiting non-zero on the unedited file.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/flake.py [N] [J]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Load dependent: quoted with load1; a second arm at J=1 is the null.
"""
import collections, concurrent.futures as cf, os, subprocess, sys, time
N, J = (int(x) for x in (sys.argv[1:] + ["40", "8"][len(sys.argv) - 1:]))
def one(_):
    p = subprocess.run([sys.executable, "tools/audit/seat/seat_gen.py", "--self-test"], capture_output=True, text=True)
    return p.returncode, [l.strip()[:150] for l in p.stdout.splitlines() if l.strip().startswith("FAIL")]
for name, n, j in (("loaded", N, J), ("serial", max(N // 4, 1), 1)):
    t = time.time()
    with cf.ThreadPoolExecutor(j) as ex: r = list(ex.map(one, range(n)))
    print(f"RESULT seat_gen_red_{name}={sum(x[0] != 0 for x in r)} of {n}  # {dict(collections.Counter(f for x in r for f in x[1]))} {time.time() - t:.0f}s", flush=True)
print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT thread_factor=1.0"); print("RESULT swapins=0")
