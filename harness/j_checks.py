#!/usr/bin/env python3
"""Judge's own checks for the D6.M2 catch-up findings, round 12. Baseline d8af6f3341834f62e33cd4fb592d1e2929ca4a17.

Metric, one per line:
  lease_names_refused   of 3 scripts given to gate_lock.needs_lease BY NAME (the finder's call), how many answer `lease`; 1 of the 3 needs one
  lease_scope_files     the same 3 scripts given in a scope file (the function's real input)
  solar_excess_<kW>     kWh tagged solar_surplus beyond what the surplus covers, 2 kW for one 15 min step
RUN (export root, with the finder's catchup-m2/ laid over it):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/judge-catchup-m2/j_checks.py
Perturbation: the surplus sweep itself; the excess must fall to 0 when the surplus covers the draw (2 kW) and when it is 0."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import contextlib, io, sys, tempfile, time
from pathlib import Path
ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / p) for p in ("dev/audit/rounds/round12/D6/catchup-m2", "custom_components", "tests", "tests/hastub")]
c0, t0 = time.process_time(), time.thread_time()
import findings2 as f2
import numpy as np
import gate_lock
from heatpump_optimizer import narrative, optimizer as opt

names = ("tests/stress.py", "tests/harness_headers.py", "tests/open_meteo.py")
by_name = [gate_lock.needs_lease(n + "\n") for n in names]
print("RESULT lease_names_refused=%d of 3 %s" % (by_name.count("lease"), by_name))
got = []
with tempfile.TemporaryDirectory() as d:
    for form in ("{}", "tests/{}"):
        row = []
        for n in names:
            p = Path(d) / "scope"
            p.write_text(form.format(Path(n).name) + "\n")
            row.append(gate_lock.needs_lease(str(p)))
        got.append(row)
print("RESULT lease_scope_files=%s (bare name, tests/ name; stress, harness_headers, open_meteo)" % got)
for kw in (0.0, 0.05, 0.5, 1.0, 2.0):
    n = 96
    power, sur = np.zeros(n), np.zeros(n)
    power[3], sur[3] = 2.0, kw
    r = opt.classify_space_steps(power, np.linspace(1, 2, n), np.full(n + 1, 21.0), np.full(n, 17.0), np.ones(n), sur, n)
    tag = narrative.group_by_reason(list(power), [1.0] * n, r, 0.25).get("solar_surplus", {}).get("kwh", 0.0)
    print(f"RESULT solar_excess_{kw}={max(tag - min(2.0, kw) * 0.25, 0.0):.3f} kWh (tagged {tag:.3f})")
for key in ("translated_names", "translation_constraints"):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        m, _ = f2.f1.FINDINGS[key][1]()
        v = m()
    print("RESULT %s=%s" % (key, v)); print(b.getvalue()[:6000])
print("RESULT thread_factor=%.3f" % ((time.process_time() - c0) / (time.thread_time() - t0)))
print("RESULT load1=%.2f" % os.getloadavg()[0])
