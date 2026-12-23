#!/usr/bin/env python3
"""golden.py's mode comment ("34 of 55 ... config_flow is one of the thirty-four"), held to the strict comparison it describes.

Metric: statements of that comment the strict comparison contradicts (scenario total; config_flow always moving).
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/golden_claims.py [--perturb]
Expected at baseline 3b7bae2f984d, exact: golden_claims.out. Machine: 4-core Linux x86_64.
Key: check_all's return over the committed fixture, and the scenario tables' own length (+1 for config_flow).
Hooks tests/golden.py:check_all, SCENARIOS, coordinator_scenarios, capture_config_flow. Perturbation (--perturb, in
memory): two scenarios fewer and a config-flow capture that differs; false_statements goes to 0.
The full strict run (GOLDEN_MODE=strict tests/golden.py, minutes) printed 56 of 57 changed on this machine.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import contextlib, io, re, sys, time
from pathlib import Path
sys.path[:0] = ["tests"]
import golden
t0, h0 = time.process_time(), time.thread_time()
if "--perturb" in sys.argv:
    for k in list(golden.SCENARIOS)[:2]: del golden.SCENARIOS[k]
    golden.capture_config_flow = lambda *a, **k: {"planted": 1}
flat = re.sub(r"\s+", " ", Path("tests/golden.py").read_text().replace("\n#", " "))
total = len(golden.SCENARIOS) + len(golden.coordinator_scenarios()) + 1
buf = io.StringIO()
with contextlib.redirect_stdout(buf): rc = golden.check_all("config_flow")
assert "config_flow" in buf.getvalue(), buf.getvalue()
bad = ("`34 of 55 GOLDEN SCENARIOS CHANGED`" in flat and total != 55) + ("is one of the thirty-four" in flat and rc == 0)
print(f"RESULT scenarios={total} scenarios\nRESULT config_flow_strict_rc={rc} rc\nRESULT false_statements={bad} statements of 2")
p, h = time.process_time() - t0, time.thread_time() - h0
print(f"RESULT thread_factor={p / h:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((x.split()[1] for x in open("/proc/vmstat") if x.startswith("pswpin ")), "0"))
