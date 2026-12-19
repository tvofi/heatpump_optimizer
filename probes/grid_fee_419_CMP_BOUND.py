"""Probe: grid_fee.py:419 CMP_BOUND (min_component, `rule.rate < lowest` -> `rule.rate <= lowest`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/grid_fee_419_CMP_BOUND.py
Instrumented: custom_components/heatpump_optimizer/grid_fee.py:min_component, whose
  (value, source) pair coordinator.py:7427-7429 publishes as the `grid_fee_sign` repair issue's
  {rate, source} placeholders.
Fixture: rules mode, fixed -0.10 SEK/kWh, rules "= -0.10" (a negative rule tying the negative
  fixed component -- a hand-edited or pre-D4-05 store). Metric keys: min_component -> value and
  source; the repair issue fires either way (value < 0), only the named source differs.
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402

F = "custom_components/heatpump_optimizer/grid_fee.py"
L = 419
OLD = "            if rule.rate < lowest:"
ARMS = {"orig": None, "mutant": "            if rule.rate <= lowest:", "null": OLD + "  # probe-null"}

for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    sched = mod.GridFeeSchedule(mode=mod.MODE_RULES, fixed=-0.10, rules=mod.parse_rules("= -0.10"))
    value, source = mod.min_component(sched)
    print(f"RESULT {arm}.sign_issue_rate={value:.2f} SEK/kWh")
    print(f"RESULT {arm}.sign_issue_source={source}")
