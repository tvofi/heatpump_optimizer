"""x16.py TREE [HOUSE]: every hot-water plan built in one house's exchange, with the miss and the published objective it would have beside each room-heat plan."""
import sys
tree, i = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 16
sys.argv = ["x", tree, "/dev/null", "none"]
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/houses.py").read())
q = lambda v: [round(float(np.sum(np.asarray(v, float)[k:k + 6])) / 4, 1) for k in range(0, len(v), 6)]
log, pub = [], {}
db = O._dhw_build


def build(planner, h, p_max, **k):
    r = db(planner, h, p_max, **k)
    log.append((np.asarray(r[0].schedule, float).copy(), np.asarray(r[1], float).copy(), planner.charge_runs is not None, k.get("space_demand")))
    return r


O._dhw_build = build
pw = O._published_walk


def published(opt, h, planner, space_of, objective, p_max, plan, *a, **k):
    pub.update(opt=opt, h=h, objective=objective)
    r = pw(opt, h, planner, space_of, objective, p_max, plan, *a, **k)
    log.append(("PUBLISHED", a[0], np.asarray(r[0], float).copy(), np.asarray(r[1], float).copy()))
    return r


O._published_walk = published
opt0 = O.HeatPumpOptimizer.optimize
keep = {}
O.HeatPumpOptimizer.optimize = lambda self, *a, **k: keep.setdefault("r", opt0(self, *a, **k))
print(solve(*HOUSES[i]))
o, h, objective = pub["opt"], pub["h"], pub["objective"]
draws = o.model.dhw_draw_rates(np.asarray(h.step_hours, dtype=float) % 24.0)


def value(space, dhw):
    w = o.model.simulate_trajectory_with_dhw(initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw, weather=O.WeatherSeries.from_horizon(h),
                                             step_hours=h.step_hours, dt_hours=h.dt, dhw_draw_rates=draws, valve_targets=h.valve_targets)
    flux = O.combi_dhw_net_series(o.model, w[5], dhw, draws, h.outdoor_temps, h.humidity, dt_hours=h.dt, level_kw=space + dhw)
    short = np.maximum(REQ - np.asarray(w[4], float)[1:len(REQ) + 1], 0.0)
    return round(float(objective(space, dhw, flux, o._space_avail)), 1), round(float(short.max()), 3), round(float(w[0].max()), 2), round(float(w[0][-1]), 2)


REQ = next(e[1] for e in log if not isinstance(e[0], str))
spaces = {}
for e in log:
    if isinstance(e[0], str):
        spaces[tuple(q(e[2]))] = e[2]
        print("published arm", e[1], "space", q(e[2]), "hot water", q(e[3]), "bought", round(e[3].sum() / 4, 2), "objective, worst shortfall K, highest and last room", value(e[2], e[3]))
for e in log:
    if not isinstance(e[0], str):
        REQ = e[1]
        print("built", "to commit" if e[2] else "levels   ", q(e[0]), "bought", round(e[0].sum() / 4, 2), "beside space", None if e[3] is None else q(e[3]), {str(s): value(v, e[0]) for s, v in spaces.items()})
