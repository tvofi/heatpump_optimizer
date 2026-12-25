"""python q231.py TREE ROW: is the store kept hotter or longer than taps and radiators ask? The latest-charge plan offered though no room is too warm."""
import json
import sys
import os
D = os.path.dirname(os.path.abspath(__file__)) + "/"
s = open(D + "many.py").read()
i = s.index("seen, real_opt")
sys.argv = ["many.py", sys.argv[1], "q", sys.argv[2]]
exec(s[:i])


def la(opt, h, planner, draws, through, shipped, p_max):
    p, air = opt.model.params, O._air(opt, h, shipped)
    need, tank = np.asarray(opt._dhw_requirement)[:h.n_steps], np.asarray(shipped.walk[5])[1:]
    total = shipped.space + shipped.dhw
    print("limit %.1f pump %.1f kW, cop %.2f, store %.0f kWh/K, room %.1f..%.1f, floor %.1f" % (p.dhw_store.charge_max_temp, p_max, opt.model.marginal_cop(float(np.mean(h.outdoor_temps)), "dhw", 50.0, None), p.dhw_store.capacity_kwh_per_c, air.min(), air.max(), h.temp_min_bounds.min()))
    print("steps at full power %d of %d, kWh %.1f; tank short %d steps, %.1f K*h; tank above need by >2 K at %d steps, of them followed by no short step in the next 2 h %d" % (
        int((total > p_max - 0.1).sum()), total.size, total.sum() / 4, int((need - tank > 0.02).sum()), np.maximum(need - tank, 0).sum() / 4, int((tank - need > 2).sum()),
        sum(1 for k in np.flatnonzero(tank - need > 2) if not np.any(need[k:k + 8] - tank[k:k + 8] > 0.02) and not np.any(need[k:k + 8] > 40))))
    print(" need", need[::6].round(0).tolist())
    print(" tank", tank[::6].round(0).tolist())
    print(" kW  ", total[::6].round(1).tolist())
    print(" room", air.min(axis=0)[::6].round(1).tolist())
    O._arm_state(opt, shipped.kept)
    floor = np.minimum(h.temp_min_bounds, np.min(air, axis=0))
    late = O._latest_charges(opt, h, draws, need, floor, shipped, p_max)
    print(" late plan", None if late is None else (round(float(sum(x.sum() for x in late)) / 4, 1),))
    if late is not None:
        opt._space_avail = O._stop_availability(opt, *late, p_max)
        plan = through(O._BOTH, given=late)
        print(" shipped %.1f + %.0f, late %.1f + %.0f" % (shipped.objective_value, shipped.dhw_breach_cost, plan.objective_value, plan.dhw_breach_cost))
    O._arm_state(opt, shipped.kept)
    return shipped


O._late_arm = la
exec(s[i:])
