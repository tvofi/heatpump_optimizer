"""python n5.py TREE OUT [OLD]: the null of the sum rule, each old plan also walked and priced by the tree under test: combi houses whose plans never pass the pump's maximum, solved on one tree; argv: tree, out file."""
import hashlib, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)) + "/"
tree, out = map(os.path.abspath, sys.argv[1:3]); os.chdir(tree); sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree + "/custom_components"]
import numpy as np
from datetime import datetime
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM
BASE = dict(dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=45.0, dhw_setpoint=55.0, dhw_windows=[(6.0, 9.0), (17.0, 22.0)], dhw_daily_consumption=150.0, mixing_valve_mode="smart_write",
            dhw_combi_tank_enabled=True, combi_potable_volume_l=40.0, buffer_tank_volume=500.0, heat_loss_coefficient=0.2, max_electrical_power=6.0,
            dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
z, step = np.zeros(96), np.arange(96)
PX = {"flat": np.ones(96), "night": np.where(step < 32, 0.8, 1.6), "wave": 1.0 + 0.8 * np.sin(4 * np.pi * step / 96)}
got = {}
old = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
seen = {}
real_late = getattr(O, "_late_arm", None)


def fig(opt, h, plan):
    air = O._air(opt, h, plan)
    need, tank = np.asarray(opt._dhw_requirement)[:h.n_steps], np.asarray(plan.walk[4])[1:]
    total = plan.space + plan.dhw
    return "price %.3f + %.1f bill %.2f kWh %.1f missed %.2f over %.2f cold %.2f" % (
        plan.objective_value, plan.dhw_breach_cost, float(np.dot(h.prices, total)) * h.dt, total.sum() * h.dt, np.maximum(need - tank, 0).sum() * h.dt,
        np.maximum(air - h.temp_max_bounds, 0).sum() * h.dt, np.maximum(h.temp_min_bounds - air, 0).sum() * h.dt)


real_arm = O._shipped_arm


def arm(opt, through, branch, serve_from):
    """Each arm of the solve, then further ones from its plan: the space solve again beside the hot water it left, from the plan it shipped, and both; and from the old plan."""
    def told(a, **k):
        plan = through(a, **k)
        if plan is not None:
            print("    %-28s %s" % (a + " " + " ".join(sorted(k)), fig(opt, seen["h"], plan)), flush=True)
        return plan
    print("   solve, cap round %s" % (serve_from is not None), flush=True)
    entry = O._arm_state(opt)
    out = real_arm(opt, told, branch, serve_from)
    print("    ships %s evaluations %d" % (fig(opt, seen["h"], out), opt._evaluations), flush=True)
    start = {"again": dict(again=True), "from it": dict(serve=out.space), "from it again": dict(serve=out.space, again=True)}
    if old is not None:
        start["from the old"] = dict(serve=np.array(old[seen["name"]][1]))
    for tag, k in start.items():
        O._arm_state(opt, entry)
        e = opt._evaluations
        plan = through(O._BOTH, **k)
        print("      + %-24s %s evaluations %d" % (tag, fig(opt, seen["h"], plan), opt._evaluations - e), flush=True)
        opt._evaluations = e
    O._arm_state(opt, out.kept)
    return out


real_solve = O.HeatPumpOptimizer._optimize_with_dhw


def with_h(self, h, *a, **k):
    seen["h"] = h
    return real_solve(self, h, *a, **k)


if real_late is not None:
    O._shipped_arm, O.HeatPumpOptimizer._optimize_with_dhw = arm, with_h
for two in (True, False):
    for air in (12.0, 7.0, 2.0):
        for px in PX:
            for lim in (50.0, 55.0):
                name = f"{'two' if two else 'one'} {air:g} {px} {lim:g}"
                seen.clear()
                print('==', name, 'old', None if old is None else old[name][0], flush=True)
                seen["name"] = name
                p = TM.ThermalParameters(**{**BASE, "cop_flow_carnot": True, "dhw_legionella_enabled": False, "two_zone_enabled": two, "dhw_setpoint": lim})
                st = TM.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=45.0, dhw_temperature=45.0,
                                     outdoor_temperature=air, dhw_hours_since_legionella=48.0)
                r = O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig()).optimize(inputs=solve_inputs(
                    initial_state=st, prices=PX[px], outdoor_temps=np.full(96, air), wind_speeds=z, precipitation=z, solar_radiation=z, start_time=datetime(2026, 1, 15, 0, 0)))
                got[name] = (float(r.objective_value), np.asarray(r.power_schedule).tolist(), np.asarray(r.dhw_power_schedule).tolist())
                json.dump(got, open(out, "w"))
                print(name, "| own price %.3f + %.1f" % (r.objective_value, r.dhw_breach_cost), flush=True)
                for part in ():
                    if part in seen:
                        print("    %-6s %s" % (part, seen[part]), flush=True)
print("done", len(got))
