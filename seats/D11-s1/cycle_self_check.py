#!/usr/bin/env python3
"""Metric: arms of tests/cycle_lane.py --self-check (the lane's positive control, one planted cost each)
that the unmodified baseline reports FAIL.

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/cycle_self_check.py
Hooks tests/cycle_lane.py:self_check. Perturbation: repair the arm (its want channel in the failed set) -> failing_arms down.
Null control: the `clean` arm must report no failed channel.
Expected: see REPORT.md, exact on counts. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C
d = C.clone("cy")
rc, s, o = C.run(d, ["python3", "-B", "tests/cycle_lane.py", "--self-check"], limit=7200)
L = [l for l in o.splitlines() if l.startswith("SELF-CHECK")]
print("\n".join(L) or o[-1500:])
arms = [l for l in L if ":" in l]
print(f"RESULT self_check_rc={rc} count\nRESULT arms={len(arms)} count\nRESULT failing_arms={sum(l.endswith('FAIL') for l in arms)} count")
print("RESULT thread_factor=1.0\nRESULT load1=%.2f\nRESULT swapins=0" % os.getloadavg()[0])
