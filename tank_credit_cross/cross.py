"""cross.py dump TREE HOUSE NUDGE OUT | judge TREE HOUSE NUDGE IN...: a tree's shipped schedules to the last bit, then those schedules judged by TREE's
own requirement, joint walk, hot-water miss and settled objective, beside the plan TREE ships itself."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
mode, tree, i, nudge, *files = sys.argv[1:]
i, nudge, files = int(i), float(nudge), [os.path.abspath(f) for f in files]
sys.argv = ["x", tree, "/dev/null", "none"]
exec(open(HERE + "/houses.py").read())
pub, keep = {}, {}
pw, opt0 = O._published_walk, O.HeatPumpOptimizer.optimize


def published(opt, h, planner, space_of, objective, p_max, plan, *a, **k):
    pub.update(opt=opt, h=h, objective=objective)
    return pw(opt, h, planner, space_of, objective, p_max, plan, *a, **k)


def optimize(self, *a, **k):
    keep["r"] = opt0(self, *a, **k)
    return keep["r"]


O._published_walk, O.HeatPumpOptimizer.optimize = published, optimize
row = HOUSES[i]
print(os.path.basename(tree), mode, "house", i, "price change", nudge, solve(*row, prices=day(row[3], row[4] * 4) * (1 + nudge)))
r, o, h = keep["r"], pub["opt"], pub["h"]
req = np.asarray(o._dhw_requirement, float)
if mode == "dump":
    json.dump({"tree": os.path.basename(tree), "space": [float(x) for x in r.power_schedule], "dhw": [float(x) for x in r.dhw_power_schedule], "req": req.tolist()}, open(files[0], "w"))
    sys.exit(0)
draws = o.model.dhw_draw_rates(np.asarray(h.step_hours, dtype=float) % 24.0)


def judge(name, space, dhw, need):
    space, dhw = np.asarray(space, float), np.asarray(dhw, float)
    w = o.model.simulate_trajectory_with_dhw(
        initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw, weather=O.WeatherSeries.from_horizon(h),
        step_hours=h.step_hours, dt_hours=h.dt, dhw_draw_rates=draws, valve_targets=h.valve_targets)
    flux = O.combi_dhw_net_series(o.model, w[5], dhw, draws, h.outdoor_temps, h.humidity, dt_hours=h.dt, level_kw=space + dhw)
    tank = np.asarray(w[4], float)
    gap = need - tank[len(tank) - len(need):]
    print("  ", name, "bought", round(float(space.sum() + dhw.sum()) / 4, 2), "objective", round(float(pub["objective"](space, dhw, flux, o._space_avail)), 2),
          "miss", round(float(O.hot_water_breach_cost(need, w[4], h.prices)), 2), "worst shortfall K", round(float(gap.max()), 3), "at step", int(gap.argmax()),
          "steps short", int((gap > 1e-6).sum()), "highest room", round(float(w[0].max()), 3), "last", round(float(w[0][-1]), 3))
    hourly = lambda v: [round(float(v[k:k + 4].sum()) / 4, 2) for k in range(0, len(v), 4)]
    print("       space", hourly(space), "hot water", hourly(dhw))
    print("       store C", np.round(tank[::4], 1).tolist())


judge("its own plan, own requirement", r.power_schedule, r.dhw_power_schedule, req)
for f in files:
    d = json.load(open(f))
    theirs = np.asarray(d["req"], float)
    judge("the plan of " + d["tree"] + ", this tree's requirement", d["space"], d["dhw"], req)
    judge("the plan of " + d["tree"] + ", " + d["tree"] + "'s requirement", d["space"], d["dhw"], theirs)
    off = np.flatnonzero(np.abs(theirs - req) > 1e-9)
    print("   requirements differ at", len(off), "of", len(req), "steps", [(int(k), round(float(theirs[k]), 3), round(float(req[k]), 3)) for k in off[:16]])
    ss, room = O.HeatPumpOptimizer._solve_space, np.asarray(d["space"], float)

    def given(self, *a, **k):
        x, *rest = ss(self, *a, **k)
        return (room.copy() if np.sum(x) > 1 else x, *rest)

    O.HeatPumpOptimizer._solve_space = given
    print("   this tree's own solve, its room-heat descent replaced by the plan of " + d["tree"] + ":", solve(*row, prices=day(row[3], row[4] * 4) * (1 + nudge)))
    O.HeatPumpOptimizer._solve_space = ss
