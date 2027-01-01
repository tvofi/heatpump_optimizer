"""D0-s1-73, the verifier's own: does clipping the starts ever change the shipped plan? METRIC d = ranking score as shipped minus with every start
clipped to its bounds, over random manual space pins (seed 7; 2-5 off or on blocks of 1-6 h) at work budgets none, 75000 (first after a kill), 18750 (least).
RUN  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D0-1/v2_pins.py I/M"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2common as v, arms
import numpy as np, dataclasses
i, m = map(int, sys.argv[1].split("/"))
rng = np.random.default_rng(7); jobs = []
for k in range(16):
    pins = np.full(96, np.nan)
    for _ in range(rng.integers(2, 6)):
        a = int(rng.integers(0, 90)); pins[a:a + int(rng.integers(4, 25))] = float(rng.random() < .25)
    jobs.append((k, pins, bool(k % 2), ("winter_typical", "winter_extreme", "winter_narrow", "flat")[k % 4 if k < 8 else (k // 2) % 4]))
for k, pins, dhw, p in jobs[i::m]:
    for budget in (None, 75000.0, 18750.0):
        got = []
        for arm in (v.contextlib.nullcontext, arms.clipped):
            opt, inp = v.house(p, "winter_cold", True, dhw, space_pins=pins)
            inp = dataclasses.replace(inp, limits=dataclasses.replace(inp.limits, work_budget=budget))
            with arm():
                r = opt.optimize(inputs=inp)
            got.append((v.score(r), float(r.predicted_cost), float(np.abs(np.asarray(r.power_schedule)).sum()), str(r.work_dropped)))
        print(f"RESULT clip_d[{k},{p},dhw={dhw},{budget}]={got[0][0] - got[1][0]:+.4f} SEK (bill {got[0][1] - got[1][1]:+.3f}) base {got[0][0]:.3f} dropped {got[0][3]}", flush=True)
v.tail()
