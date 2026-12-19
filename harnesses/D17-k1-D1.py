"""Own lens-2 harness for D17-k1-D1.
Doc: strings.json grid_fee_rules 'One rule per line ... Month, weekday and time parts are each optional;
overlapping rules add together'; grid_fee.py module doc 'every other comma, ; and a newline separate rules'.
Metric: over all ordered pairs of distinct single rules from a doc-grammar set (each valid alone, each applying on
Thu 2026-01-15 07:00), joined by newline or ';', count (a) spec_problem refusals (the flow's validator) and
(b) GridFeeSchedule.from_config(rules mode).current_fee at that instant != sum of the two rates.
Split by whether line 2 begins with a digit (a time-only rule) or a letter / '='.
"""
import sys, itertools
sys.path[:0] = ["custom_components"]
from datetime import datetime
from heatpump_optimizer import grid_fee, const
RULES = [("= 0.05", .05), ("06:00-22:00 = 0.3", .3), ("Jan = 0.11", .11), ("Thu = 0.02", .02),
         ("Nov-Mar Mon-Fri 06:00-22:00 = 0.25", .25), ("00:00-12:00 = 0,4", .4), ("Mon-Fri = 0.07", .07)]
W = datetime(2026, 1, 15, 7, 0)
for r, _ in RULES:
    assert grid_fee.spec_problem(r) is None and len(grid_fee.parse_rules(r)) == 1, r
stats = {}
for (a, ra), (b, rb) in itertools.permutations(RULES, 2):
    for sep in ("\n", ";", "\n\n", " ;\n"):
        spec = a + sep + b
        dig = b.strip()[0].isdigit()
        prob = grid_fee.spec_problem(spec)
        sched = grid_fee.GridFeeSchedule.from_config({const.CONF_GRID_FEE_MODE: grid_fee.MODE_RULES,
                                                      const.CONF_GRID_FEE_RULES: spec})
        fee = sched.current_fee(W)
        k = "line2_digit" if dig else "line2_other"
        s = stats.setdefault(k, [0, 0, 0])
        s[0] += 1; s[1] += prob is not None; s[2] += abs(fee - (ra + rb)) > 1e-9
        if dig and sep == "\n" and a == "= 0.05":
            print(f"RESULT example spec={spec!r} problem={prob} planned_fee={fee:.3f} expected={ra+rb:.3f}")
for k, (n, ref, mis) in sorted(stats.items()):
    print(f"RESULT {k}: refused={ref}/{n} misfee={mis}/{n}")
