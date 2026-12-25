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


def late(opt, h, planner, draws, through, shipped, p_max):
    out = real_late(opt, h, planner, draws, through, shipped, p_max)
    O._arm_state(opt, out.kept)
    seen["ships"] = fig(opt, h, out) + (" LATE" if out is not shipped else "")
    if old is not None:
        for again in (False, True):
            plan = tuple(np.array(x) for x in old[seen["name"]][1:3])
            O._arm_state(opt, shipped.kept)
            opt._space_avail = O._stop_availability(opt, *plan, p_max)
            seen["old%d" % again] = fig(opt, h, through(O._BOTH, given=plan, again=again))
    O._arm_state(opt, out.kept)
    return out


if real_late is not None:
    O._late_arm = late
for two in (True, False):
    for air in (12.0, 7.0, 2.0):
        for px in PX:
            for lim in (50.0, 55.0):
                name = f"{'two' if two else 'one'} {air:g} {px} {lim:g}"
                seen.clear()
                seen["name"] = name
                p = TM.ThermalParameters(**{**BASE, "cop_flow_carnot": True, "dhw_legionella_enabled": False, "two_zone_enabled": two, "dhw_setpoint": lim})
                st = TM.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=45.0, dhw_temperature=45.0,
                                     outdoor_temperature=air, dhw_hours_since_legionella=48.0)
                r = O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig()).optimize(inputs=solve_inputs(
                    initial_state=st, prices=PX[px], outdoor_temps=np.full(96, air), wind_speeds=z, precipitation=z, solar_radiation=z, start_time=datetime(2026, 1, 15, 0, 0)))
                got[name] = (float(r.objective_value), np.asarray(r.power_schedule).tolist(), np.asarray(r.dhw_power_schedule).tolist())
                json.dump(got, open(out, "w"))
                print(name, "| own price %.3f + %.1f" % (r.objective_value, r.dhw_breach_cost), flush=True)
                for part in ("ships", "old0", "old1"):
                    if part in seen:
                        print("    %-6s %s" % (part, seen[part]), flush=True)
print("done", len(got))
