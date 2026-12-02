"""Spike (design/R11-SEAM-solver-coopt, never merges): the cost and the property of the
by-construction fix, at the scan's cells (dev/audit/harnesses/r11_honest_starts_runs.py scan).

    PYTHONPATH=tests/hastub:custom_components:tests:dev/audit/harnesses python3 coopt_cost.py [install ...]

Arms per cell, each a whole solve (stage, _co_optimize, _avoid_priced_switches, publish):
  both      the tree as it ships (two descents per stage call, the lower committed)
  operand   every stage call descends on the operand objective alone (one descent)
  unpriced  every stage call descends on the unpriced objective alone (one descent)
  fix       om._better_objective over operand and unpriced: each relaxed plan carried
            through _co_optimize and _avoid_priced_switches, the lower final shipped
  fix3      om._better_objective over both, operand and unpriced
CPU seconds per arm by time.process_time. Unlike the scan's arms, which run both descents and
discard one, operand and unpriced here run one descent per stage call, as the fix would.
Null: the empty pair, where no stop is priced: one descent, the fix is the tree's solve.
"""
import sys, time
import numpy as np
import heatpump_optimizer.optimizer as om
import r11_honest_starts_runs as H

KEPT = om._relaxed_plans


def one_arm(which):
    def relaxed(opt, rescope, scope, headroom, starts, dhw_plan):
        if not (opt.config.start_price > 0 and om._priced_stops(opt) is not None):
            return KEPT(opt, rescope, scope, headroom, starts, dhw_plan)
        if which == "operand":
            pair = om._descent_pair(opt, scope[1], scope[2])
            res = om._multi_start_minimize(pair[0], starts, scope[0], args=(dhw_plan,), maxiter=300,
                                           batch_objective=pair[1])
            return res, [np.clip(res.x, 0.0, headroom)]
        free_room, free = rescope(None)
        pair = om._descent_pair(opt, free[1], free[2], om._UNPRICED)
        res = om._multi_start_minimize(pair[0], [np.minimum(x, free_room) for x in starts], free[0],
                                       args=(dhw_plan,), maxiter=300, batch_objective=pair[1])
        return res, [np.clip(res.x, 0.0, free_room)]
    return relaxed


def solve(clamp, p_min, pair, arm, out_mean):
    om._relaxed_plans = KEPT if arm == "both" else one_arm(arm)
    holder = {}
    real = om.HeatPumpOptimizer.optimize

    def grab(self, *, inputs):
        r = real(self, inputs=inputs)
        holder["r"] = r
        return r
    om.HeatPumpOptimizer.optimize = grab
    saved = om._relaxed_plans
    try:
        # _switch_solve rebinds om._relaxed_plans to its own wrapper over what it finds; arm "both"
        # there passes everything through.
        t = time.process_time()
        H._switch_solve(clamp, p_min, pair, "both", 30, out_mean)
        return holder["r"], time.process_time() - t
    finally:
        om.HeatPumpOptimizer.optimize = real
        om._relaxed_plans = KEPT


def main():
    names = sys.argv[1:] or ["duty-cycle", "modulating clamped"]
    for name, clamp, p_min in (i for i in H.INSTALLS if i[0] in names):
        tot = {k: 0.0 for k in ("both", "operand", "unpriced")}
        above_both = above_fix = above_fix3 = 0
        for out_mean in H.SCAN_DAYS:
            got = {a: solve(clamp, p_min, H.PAIR, a, out_mean) for a in ("both", "operand", "unpriced")}
            for a in tot:
                tot[a] += got[a][1]
            obj = {a: float(r.objective_value) for a, (r, _) in got.items()}
            fix = om._better_objective(got["operand"][0], got["unpriced"][0])
            fix3 = om._better_objective(got["both"][0], fix)
            best = min(obj["operand"], obj["unpriced"])
            above_both += obj["both"] - best > 1e-4
            above_fix += float(fix.objective_value) - best > 1e-4
            above_fix3 += float(fix3.objective_value) - best > 1e-4
            print(f"{name} outdoor {out_mean}: both {obj['both']:.4f} operand {obj['operand']:.4f} unpriced "
                  f"{obj['unpriced']:.4f} fix {float(fix.objective_value):.4f} fix3 {float(fix3.objective_value):.4f}"
                  f" | cpu s both {got['both'][1]:.2f} operand {got['operand'][1]:.2f} unpriced {got['unpriced'][1]:.2f}",
                  flush=True)
        n = len(H.SCAN_DAYS)
        print(f"{name}: mean cpu s per solve: both {tot['both']/n:.2f}, fix (operand+unpriced) "
              f"{(tot['operand']+tot['unpriced'])/n:.2f}, fix3 {(tot['both']+tot['operand']+tot['unpriced'])/n:.2f};"
              f" days above the better one-descent arm: both {above_both}, fix {above_fix}, fix3 {above_fix3} of {n}")
        nb, tb = solve(clamp, p_min, (0.0, 0.0), "both", 2.0)
        no, to = solve(clamp, p_min, (0.0, 0.0), "operand", 2.0)
        same = np.array_equal(nb.power_schedule, no.power_schedule) and np.array_equal(nb.dhw_power_schedule, no.dhw_power_schedule)
        print(f"{name} null (empty pair): arms ship one plan {same}, cpu s {tb:.2f} / {to:.2f}", flush=True)


main()
