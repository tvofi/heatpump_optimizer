"""Probe: defrost.py:184 CMP_BOUND in _interp_position (`value < centers[i + 1]` -> `<=`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/defrost_184_CMP_BOUND.py
Instrumented: DefrostDerate.factor (the COP/capacity multiplier every frost-band plan step reads) on a
  learner fed 50 inferred observations of ratio 0.8 in each of the four buckets around TEMP_CENTERS[0..1]
  (so they hold one identical value) and 50 of ratio 0.7 at TEMP_CENTERS[2] = 1.0 C, HUMIDITY_CENTERS[1], queried at outdoor -2.5 C (exactly TEMP_CENTERS[1], an interior
  centre) over humidities 35.0..85.5 in 0.1 steps. Orig lands in cell (1, u=0) whose four
  neighbours include the learned cell, so it takes the four-weight sum; the mutant lands in
  (0, u=1.0) whose four neighbours hold the one identical value, so it takes the uniform shortcut (defrost.py:363).
  Same value in exact arithmetic; the readings show the float difference.
Metric keys: n_humidities_bitwise_differ = how many of the 506 queries return a different float from
  the unmutated module; max_abs_diff; at_70_1 = factor(-2.5, 70.1) repr.
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402

F = "custom_components/heatpump_optimizer/defrost.py"
L = 184
OLD = "        if value < centers[i + 1]:"
ARMS = {"orig": None, "mutant": "        if value <= centers[i + 1]:", "null": OLD + "  # probe-null"}
HUMS = [round(35.0 + 0.1 * k, 1) for k in range(506)]

def series(mod):
    x = mod.DefrostDerate()
    for _ in range(50):
        for t in (0, 1):
            for h in (0, 1):
                x.observe(mod.TEMP_CENTERS[t], mod.HUMIDITY_CENTERS[h], 0.8)
        x.observe(mod.TEMP_CENTERS[2], mod.HUMIDITY_CENTERS[1], 0.7)
    return [x.factor(-2.5, h) for h in HUMS]

ref = series(_mut.load(F, L, OLD, None))
for arm, new in ARMS.items():
    s = series(_mut.load(F, L, OLD, new))
    diffs = [abs(a - b) for a, b in zip(s, ref) if a != b]
    print(f"RESULT {arm}.n_humidities_bitwise_differ={len(diffs)} max_abs_diff={max(diffs) if diffs else 0.0!r} "
          f"at_70_1={s[HUMS.index(70.1)]!r}")
