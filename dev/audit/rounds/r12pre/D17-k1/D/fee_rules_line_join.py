"""D17-k1-D1: a rule line ending in a digit, followed by a line starting with a digit, is one rule.

Run (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/D/fee_rules_line_join.py [--fix]

Metric: of N two-rule `grid_fee_rules` texts written as documented (one rule per
line, or `;`-separated; strings.json options.step.grid_fees.data_description.grid_fee_rules,
docs/configuration.md "Transfer fees and contract"), each line valid on its own,
the count the options flow's grid_fees page refuses (`refused`), and the count
whose stored text makes the coordinator plan with a fee other than the sum of
the rules at 2026-01-15 07:00 UTC, a Thursday inside both rules (`misplanned`).
Count key: the options-flow result's `errors` and the fee the production
coordinator puts into `OptimizationResult.prices` minus the spot price; never the
spec text itself.
Null control: the same rules with their lines swapped (second line starting
with a letter or `=`), expected 0 and 0.
Instrumented: heatpump_optimizer.config_flow HeatPumpOptimizerOptionsFlow.async_step_grid_fees,
heatpump_optimizer.grid_fee:parse_rules, heatpump_optimizer.coordinator.HeatPumpOptimizerCoordinator.async_run_optimization.
Perturbation (--fix): grid_fee.parse_rules splits on newline and `;` before the
decimal-comma split (in memory); expected refused=0 misplanned=0.
Expected at baseline 20d2f3a9: refused=8/8 misplanned=8/8, null 0/8 0/8 (exact counts).
Machine: the audit sandbox (Linux x86_64), Python 3.14.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
from heatpump_optimizer import grid_fee  # noqa: E402

FIX = "--fix" in sys.argv
if FIX:
    _orig = grid_fee.parse_rules

    def _fixed(spec):
        if not spec:
            return []
        rules = []
        for chunk in re.split(r"[\n;]", str(spec)):
            for line in re.split(r"(?<!\d),|,(?!\d)", chunk):
                if line.strip():
                    rules.append(grid_fee._parse_rule(line.strip()))
        return rules
    grid_fee.parse_rules = _fixed

# (first rule ending in a digit, second rule starting with a digit, total fee at Thu 07:00)
PAIRS = [
    ("= 0.07", "06:00-22:00 = 0.25", 0.32),          # the DSO row Ellevio writes, plus a day surcharge
    ("= 0.23", "07:00-20:00 = 0.10", 0.33),          # the Goteborg row, plus a surcharge
    ("Jan = 0.1", "06:00-22:00 = 0.2", 0.3),
    ("Nov-Mar = 0.05", "06:00-09:00 = 0.4", 0.45),
]
SEPS = ["\n", ";"]


def fee_in_plan(spec):
    _h, _e, coord = C.coordinator({"grid_fee_mode": "rules", "grid_fee_rules": spec}, entry_id=f"f{abs(hash(spec))}")
    _r, res = C.solve(coord)
    i = next(k for k, t in enumerate(res.timestamps) if t.hour == 7)
    return float(res.prices[i]) - float(coord._known_prices_for([res.timestamps[i]])[0])


def measure(swapped):
    refused = misplanned = n = 0
    for a, b, total in PAIRS:
        for sep in SEPS:
            spec = (b + sep + a) if swapped else (a + sep + b)
            n += 1
            flow, entry, _ = C.options_flow()
            C.submit(flow, "grid_fees", None)
            res = C.submit(flow, "grid_fees", {"grid_fee_mode": "rules", "grid_fee_rules": spec, "after_save": "menu"})
            if res.get("errors"):
                refused += 1
            fee = fee_in_plan(spec)
            if abs(fee - total) > 1e-6:
                misplanned += 1
            print(f"  {'swap' if swapped else 'case'} {spec!r:44} errors={res.get('errors')} fee_at_07={fee:.3f} want={total}")
    return refused, misplanned, n


r, m, n = measure(False)
nr, nm, nn = measure(True)
print(f"RESULT refused={r}/{n} count")
print(f"RESULT misplanned={m}/{n} count")
print(f"RESULT null_refused={nr}/{nn} count")
print(f"RESULT null_misplanned={nm}/{nn} count")
print(f"RESULT perturbation={'fix' if FIX else 'none'}")
C.footer()
