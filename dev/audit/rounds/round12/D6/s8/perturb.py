#!/usr/bin/env python3
"""False sentences of checks/part1.py before and after a production constant is moved in memory.

Metric: part-1 rows whose check returns False. Perturbation: disinfection.ON_ATTEMPTS_PER_BOOST = 10**9, under which the switch
write is retried on every update, as the Swedish repair text says; the count falls by one.
Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/perturb.py
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; linux x86_64, 4 cores.
"""
import os, sys
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).parent))
import run_checks as C

def false_rows():
    return {h for h, (v, _) in C.run("1").items() if v == "false"}

if __name__ == "__main__":
    base = false_rows()
    import heatpump_optimizer.disinfection as d
    with mock.patch.object(d, "ON_ATTEMPTS_PER_BOOST", 10**9):
        moved = false_rows()
    print("turned true:", sorted(base - moved), "turned false:", sorted(moved - base))
    print(f"RESULT false_part1={len(base)} sentences")
    print(f"RESULT false_part1_perturbed={len(moved)} sentences")
    print("RESULT thread_factor=1.0")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
