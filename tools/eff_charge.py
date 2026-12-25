"""eff_charge.py: the batch's own hot-water-run harness (dev/audit/harnesses/m4_drop.py) on cells it lacks, plus the solve's charge flag.

Metric per cell: hot-water kWh, space kWh, end tank, mode writes over the plan; flag_wrong = solves (one at each step's end) whose
`dhw_charge_under_way` from duty_switch.solve_fields differs from whether the pump model is charging then, of all solves.
Command: cd <tree> && PYTHONPATH=tests/hastub python3 <this file>.  Null: the `steady` cells (no hot water planned, none made).
"""
import multiprocessing as mp, os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/harnesses")); sys.path.insert(0, "tests")
import m4_drop as d
from types import SimpleNamespace as NS
m4, D, B = d.m4, d._DHW, d._BOTH
two = {"options": [D, B]}
def later(k, n, draw, **o): return ([1.5] * (k + 1 + n), [2] + [0] * k + [2] * n, 40.0, B, False, None, {"draw": draw, **o})
NEW = {
 "later_both_2h": later(8, 4, 0.05, **two), "later_both_5h": later(20, 4, 0.05, **two), "later_heating_5h": later(20, 4, 0.05),
 "shower_in_charge": ([1.5] * 8, [2] * 8, 42.0, B, False, None, {"draw": 0.0, "shower": (12, 22, 6.0), **two}),
 "shower_heating": ([1.5] * 8, [2] * 8, 42.0, "Heating", False, None, {"draw": 0.0, "shower": (12, 22, 6.0)}),
 "crosses_start": ([1.5] * 8, [0, 2, 2, 2, 2, 2, 2, 0], 43.6, "Heating", False, None, {"draw": 0.25}),
 "crosses_start_both": ([1.5] * 8, [0, 2, 2, 2, 2, 2, 2, 0], 43.6, B, False, None, {"draw": 0.25, **two}),
 "later_both_fall": later(16, 6, 0.25, **two), "later_both_fall_long": later(30, 6, 0.15, **two),
 "gap_no_pass": ([1.5] * 8, [2, 2, 2, 2, 2, 2, 2, 2], 40.0, B, False, None, {"draw": 0.6, **two}),
 "steady": ([1.5] * 6, [0] * 6, 46.0, "Heating", False, None, {}),
}
ALL = {**d.OPEN, **NEW}
def job(j):
    name, klass = j; d.OPEN.update(NEW); more = ALL[name][6]; flags = []; orig = m4.Pump.minute
    def minute(self, m):
        a, b, kw = more.get("shower", (0, 0, 0))
        if a <= m < b: self.DRAW_KW = kw
        elif "shower" in more: self.DRAW_KW = more.get("draw", 0.0)
        orig(self, m)
        if (m + 1) % 15 == 0:
            c = self.coord if hasattr(self, "coord") else self.c; rec = d.duty_switch.record_for(c); inp = c.arbiter_inputs()
            mode = d.pump_mode.capability(getattr(d.pa._slot_state(inp, "mode"), "state", None))
            f = d.duty_switch.solve_fields(rec, d._S(), NS(mode=mode, mode_observed=mode.known), c.action)["state"].dhw_charge_under_way
            flags.append((bool(f), bool(self.dhw_run)))
    m4.Pump.minute = minute; out = d.case((name, "today", klass))
    return f"{out.replace(' today     ','')} flag_wrong={sum(a != b for a, b in flags)}/{len(flags)} false_yes={sum(a and not b for a, b in flags)}"
if __name__ == "__main__":
    with mp.get_context("fork").Pool(3, maxtasksperchild=1) as p:
        print("\n".join(p.map(job, [(n, k) for n in ALL for k in ("unsettled", "follows")], chunksize=1)))
