"""Spike (design/R11-SEAM-solver-coopt, never merges): CPU per inner solve of the shared-descent
fix3 variant, and the _optimize_with_dhw calls one optimize (one cycle) makes, at the scan's cells.

    PYTHONPATH=tests/hastub:custom_components:tests:dev/audit/harnesses OPENBLAS_NUM_THREADS=1 \
        python3 shared_cost.py [install ...]

Arms as coopt_cost.py (both, operand, unpriced: whole solves, one descent per stage call for the
two single arms). Each arm's stage calls are timed one by one. The shared variant runs the both
branch whole, and the operand and unpriced branches without their first stage call, whose relaxed
plan the both branch's first call already computed:
    shared = both + (operand - operand's first stage call) + (unpriced - unpriced's first stage call)
every term a measured process-CPU interval of the same cell.
"""
import sys, time
import numpy as np
import heatpump_optimizer.optimizer as om
import r11_honest_starts_runs as H

KEPT = om._relaxed_plans
OWD = om.HeatPumpOptimizer._optimize_with_dhw


def one_arm(which):
    def relaxed(opt, rescope, scope, headroom, starts, dhw_plan):
        if which == "both" or not (opt.config.start_price > 0 and om._priced_stops(opt) is not None):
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
    inner = one_arm(arm)
    spent, owd = [], [0]

    def timed(*a):
        t = time.process_time()
        r = inner(*a)
        spent.append(time.process_time() - t)
        return r

    def counted(self, *a, **k):
        owd[0] += 1
        return OWD(self, *a, **k)
    holder = {}
    real = om.HeatPumpOptimizer.optimize

    def grab(self, *, inputs):
        holder["r"] = r = real(self, inputs=inputs)
        return r
    om._relaxed_plans = timed
    om.HeatPumpOptimizer.optimize = grab
    om.HeatPumpOptimizer._optimize_with_dhw = counted
    try:
        t = time.process_time()
        H._switch_solve(clamp, p_min, pair, "both", 30, out_mean)
        total = time.process_time() - t
    finally:
        om.HeatPumpOptimizer.optimize = real
        om.HeatPumpOptimizer._optimize_with_dhw = OWD
        om._relaxed_plans = KEPT
    return holder["r"], total, spent, owd[0]


def main():
    names = sys.argv[1:] or ["duty-cycle", "modulating clamped"]
    for name, clamp, p_min in (i for i in H.INSTALLS if i[0] in names):
        tot = {"both": 0.0, "fix3": 0.0, "shared": 0.0}
        calls, stage, above = set(), set(), 0
        for out_mean in H.SCAN_DAYS:
            got = {a: solve(clamp, p_min, H.PAIR, a, out_mean) for a in ("both", "operand", "unpriced")}
            b, o, u = got["both"], got["operand"], got["unpriced"]
            tot["both"] += b[1]
            tot["fix3"] += b[1] + o[1] + u[1]
            tot["shared"] += b[1] + (o[1] - o[2][0]) + (u[1] - u[2][0])
            calls |= {b[3], o[3], u[3]}
            stage |= {len(b[2]), len(o[2]), len(u[2])}
            fix3 = om._better_objective(b[0], om._better_objective(o[0], u[0]))
            best = min(float(o[0].objective_value), float(u[0].objective_value))
            above += float(fix3.objective_value) - best > 1e-4
            print(f"{name} outdoor {out_mean}: cpu s both {b[1]:.2f} operand {o[1]:.2f} (first call {o[2][0]:.2f}) "
                  f"unpriced {u[1]:.2f} (first call {u[2][0]:.2f}) | _optimize_with_dhw calls {b[3]}", flush=True)
        n = len(H.SCAN_DAYS)
        print(f"{name}: mean cpu s per inner solve: today {tot['both']/n:.2f}, fix3 {tot['fix3']/n:.2f}, "
              f"fix3 shared {tot['shared']/n:.2f}; _optimize_with_dhw calls per optimize {sorted(calls)}; "
              f"stage calls per solve {sorted(stage)}; fix3 days above the better arm {above} of {n}", flush=True)


main()
