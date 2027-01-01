#!/usr/bin/env python3
"""D3-s1 round 13, step M5: what each section of the long scripts spends and asserts.

METRIC  solves = entries of HeatPumpOptimizer.optimize (sys.monitoring PY_START on its code), checks =
        R.check calls, cpu_s = the section's process time (provisional), per section of one script.
RUN     python3 dev/audit/rounds/round13/D3/s1/m5_table.py OUTDIR   (the *.jsonl.m5.json fork_drive.py drive wrote)
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux, 4 cores, shared box
HOOKS   optimizer:HeatPumpOptimizer.optimize. PERTURB drop a section from the script: its row goes.
"""
import glob, json, os, sys
T = [0, 0, 0.0]
for p in sorted(glob.glob(sys.argv[1] + "/*.m5.json")):
    n = os.path.basename(p)[:-14]; r = json.load(open(p))
    if n == "goldgap": continue
    s, c, w = (sum(x[k] for x in r) for k in (1, 2, 3)); T = [T[0] + s, T[1] + c, T[2] + w]
    print(f"RESULT {n}: sections={len(r)} solves={s} checks={c} cpu_s={w:.0f} solves_per_check={s / max(c, 1):.2f} (cpu provisional)")
    for u, a, b, t in sorted(r, key=lambda x: -x[3])[:5]:
        print(f"    {t:7.1f} s  {a:5d} solves {b:5d} checks  {u[:110]}")
print(f"RESULT total solves={T[0]} checks={T[1]} cpu_s={T[2]:.0f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
