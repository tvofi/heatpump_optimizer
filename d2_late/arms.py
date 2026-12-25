"""python arms.py TREE ROWS: what each arm of a solve costs and brings, and the latest-charge plan held only to what the shipped plan serves."""
import json
import os
import sys
import time
D = os.path.dirname(os.path.abspath(__file__)) + "/"
s = open(D + "many.py").read()
i = s.index("seen, real_opt")
sys.argv = ["many.py", sys.argv[1], "dbg", sys.argv[2]]
exec(s[:i])
real_shipped, real_late = O._shipped_arm, O._late_arm


def line(opt, h, name, plan, e, c):
    air, need, tank = O._air(opt, h, plan), np.asarray(opt._dhw_requirement)[:h.n_steps], np.asarray(plan.walk[4])[1:]
    total = plan.space + plan.dhw
    print("  %-34s %5d evaluations %6.2f s | price %.2f + %.0f, at main's warmth %.2f | bill %.2f kWh %.1f missed %.2f room %.1f..%.1f over %.2f" % (
        name, opt._evaluations - e, time.process_time() - c, plan.objective_value, plan.dhw_breach_cost,
        O._without_warm_price(opt, h, plan, air), float(np.dot(h.prices, total)) * h.dt, total.sum() * h.dt,
        np.maximum(need - tank, 0).sum() * h.dt, air.min(), air.max(), np.maximum(air - h.temp_max_bounds, 0).sum() * h.dt), flush=True)


hold = {}


def shipped_arm(opt, through, branch, serve_from):
    def timed(arm, **k):
        e, c = opt._evaluations, time.process_time()
        plan = through(arm, **k)
        if plan is not None:
            line(opt, hold["h"], "%s %s" % (arm, sorted(k)), plan, e, c)
        return plan
    return real_shipped(opt, timed, branch, serve_from)


def late_arm(opt, h, planner, draws, through, shipped, p_max):
    e, c = opt._evaluations, time.process_time()
    out = real_late(opt, h, planner, draws, through, shipped, p_max)
    line(opt, h, "ships" + (" (the late plan)" if out is not shipped else ""), out, e, c)
    O._arm_state(opt, shipped.kept)
    need, tank, air = np.asarray(opt._dhw_requirement), np.asarray(shipped.walk[4])[1:], O._air(opt, h, shipped)
    held = need.copy()
    held[:h.n_steps] = np.minimum(need[:h.n_steps], tank)
    floor = np.minimum(h.temp_min_bounds, np.min(air, axis=0))
    e, c = opt._evaluations, time.process_time()
    late = O._latest_charges(opt, h, draws, held, floor, shipped, p_max)
    print("  as late as what it serves:", late is not None)
    for again in (False, True) if late is not None else ():
        O._arm_state(opt, shipped.kept)
        opt._space_avail = O._stop_availability(opt, *late, p_max)
        line(opt, h, "late held, descent %s" % again, through(O._BOTH, given=late, again=again), e, c)
    O._arm_state(opt, out.kept)
    return out


O._shipped_arm, O._late_arm = shipped_arm, late_arm
real_solve = O.HeatPumpOptimizer._optimize_with_dhw
def with_h(self, h, *a, **k):
    hold["h"] = h
    print("solve", flush=True)
    return real_solve(self, h, *a, **k)
O.HeatPumpOptimizer._optimize_with_dhw = with_h
exec(s[i:].replace("for v in range(variants):", "print('==', key, flush=True)\n        for v in range(variants):"))
