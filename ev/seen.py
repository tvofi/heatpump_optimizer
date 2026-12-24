"""What a solve every 30 minutes is told a run drew, against what the pump drew.

The slab estimate (coordinator.py _propagated_slab) advances one cycle by the power meter's reading at the cycle's end
times the cycle's length. Here the same is done to the minute log of the design's synthetic pump, on its own known rows:
usage, from a tree root holding the design's harness: ARM=none|open ENTITY_MIN=15 python3 seen.py
"""
import os
import sys

sys.path[:0] = [os.path.join(os.getcwd(), "dev/audit/harnesses"), os.path.join(os.getcwd(), "tests")]
import m4_done as done  # noqa: E402

runs, rate, arms, m4 = done.runs, done.rate, done.arms, done.m4
CYCLE = 30
runs.PUMPS, arms.CELLS = runs.SET_PUMPS, runs.SET_CELLS
for name in ("4x1", "3x3"):
    runs.RUNS = runs.SETS[name]
    for pump in ("5", "8", "6b"):
        m4.F_KW, m4.P_KW, level = runs.PUMPS[pump]
        arms.BASE["lvl"] = level
        space = [0.0] * (runs.RUNS[-1][0] + runs.RUNS[-1][1] + 4)
        for first, steps in runs.RUNS:
            space[first:first + steps] = [level] * steps
        drawn, seen, blind, n = 0.0, [], 0, 0
        for cell in (0, 5, 8, 11):
            log = []
            rate.run("ret_cold", "each1", arms.CELLS[cell], idle=0.1, space=space, log=log)
            for first, steps in runs.RUNS:
                a, b = first * 15, (first + steps) * 15
                drew = sum(k for _s, k, _q in log[a:b + CYCLE]) / 60
                drawn += drew
                for phase in range(0, CYCLE, 5):  # where in its half hour the cycle reads the meter
                    told = sum(log[m][1] for m in range(a + phase, b + CYCLE, CYCLE)) * CYCLE / 60
                    seen.append(told / drew)
                    n += 1
                    blind += told < 0.5 * drew
        seen.sort()
        print(f"{done.ARM:5s} set {name} pump {pump:2s}: told/drawn, least {seen[0]:.2f}, median {seen[len(seen) // 2]:.2f}, "
              f"most {seen[-1]:.2f}; told under half of it in {blind} of {n}", flush=True)
