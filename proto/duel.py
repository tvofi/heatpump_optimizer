"""duel.py ROWS OUT K/N HOWMANY: per row, each arm's plan judged in the reference plant by today's own objective (bill, comfort at the product's
weights, starts, end heat), two price variants each (the null). Run from a tree's root with PYTHONPATH=tests/hastub:tests:custom_components:<here>."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import dataclasses, json, random, sys, time, warnings
import numpy as np
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM
from engines import arm, Fine
from population import problem, START
warnings.simplefilter("ignore")
rows, out, part, every = sys.argv[1:5]
k, of = map(int, part.split("/"))
SCORED = []
real = O.HeatPumpOptimizer._solve_objectives
def objectives(self, h):
    SCORED[:] = [h]; return real(self, h)
O.HeatPumpOptimizer._solve_objectives = objectives

def solve(kind, w, name, variant):
    params, cfg, state, px, ot, wi, ra, so = problem(kind, w)
    asked = px * (1.0 + 1e-6 * (np.random.default_rng(variant).uniform(-1, 1, len(px)) if variant else 0.0))
    o = O.HeatPumpOptimizer(TM.ThermalModel(arm(params, name)), cfg)
    t = time.process_time()
    r = o.optimize(inputs=solve_inputs(initial_state=state, prices=asked, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=START))
    return r, time.process_time() - t, SCORED[0], params, cfg, state, px, (ot, wi, ra, so)

def judge(r, base):
    """The plan's number in the reference plant, by today's objective, and the kelvin-hours beside it."""
    h, params, cfg, state, px, ws = base
    arm(params, "today")
    model = Fine(params)
    opt = O.HeatPumpOptimizer(model, cfg)
    opt._dhw_requirement = None
    space = np.asarray(r.power_schedule, float); hot = np.asarray(r.dhw_power_schedule, float) if len(r.dhw_power_schedule or ()) else np.zeros(len(space))
    valve = np.asarray(r.valve_target_schedule, float) if len(r.valve_target_schedule or ()) else None
    w = TM.WeatherSeries(*(np.asarray(x) for x in ws)) if False else TM.WeatherSeries(outdoor_temps=ws[0], wind_speeds=ws[1], precipitation=ws[2], solar_radiation=ws[3], dhw_power_kw=hot if hot.any() else None)
    t = model.simulate_trajectory(state, space, w, dt_hours=0.25, valve_targets=valve)
    air = [t[2][1:], t[3][1:]] if params.two_zone_enabled else [t[0][1:]]
    lo, hi = np.min(air, axis=0), np.max(air, axis=0)
    mass = [(params.slab_thermal_mass, t[1])] + ([(params.upper_floor_thermal_mass, t[2]), (params.lower_floor_thermal_mass, t[3])] if params.two_zone_enabled else [(params.room_thermal_mass, t[0])])
    if t[4] is not None and len(r.buffer_temp_trajectory or ()): mass.append((params.buffer_tank_thermal_mass, t[4]))
    unit = (float(np.percentile(px, 25)) / 4 + float(px.mean()) / 3) / 2
    dhw_t = np.asarray(r.dhw_temp_trajectory or [0.0], float)
    bill = 0.25 * float(((space + hot) * px).sum())
    dt = 0.25
    target = cfg.target_temp
    comfort = {k: dt * float(v.sum()) for k, v in (("cold", np.maximum(cfg.min_temp - lo, 0)), ("hot", np.maximum(hi - cfg.max_temp, 0)))}
    dev = dt * float(sum(((a - target) ** 2).sum() for a in air) / len(air))
    on = (space + hot) > 0.05
    even = bill - unit * sum(m * (x[-1] - x[0]) for m, x in mass) - (unit * params.dhw_tank_thermal_mass * float(dhw_t[-1] - dhw_t[0]) if hot.any() and not params.combi_tank_active else 0.0)
    fine_room = t[0]
    own = np.asarray(r.room_temp_trajectory, float)
    return {"even": even, "bill": bill, **comfort, "dev2": dev, "starts": float(on[0]) + float((on[1:] & ~on[:-1]).sum()), "obj_fine": score(opt, h, model, space, hot, valve),
            "miss_k": float(np.abs(own - fine_room).max()) if len(own) == len(fine_room) else None}

def score(opt, h, model, space, hot, valve):
    try:
        h = dataclasses.replace(h, valve_targets=valve)
        obj = real(opt, h)[1 if hot.any() or True else 0]
        try: return float(obj(space, hot, None, O._stop_availability(opt, space, hot, float(model.params.max_electrical_power))))
        except TypeError: return float(obj(space))
    except Exception as err:
        return f"{type(err).__name__}: {err}"[:160]

got = json.load(open(rows))
sample = random.Random(12).sample([g for g in got if g[0] != "table"], min(int(every), sum(g[0] != "table" for g in got)))  # any prefix is a fair sample
sample = sample if len(sample) else got
arms = sys.argv[5].split(",") if len(sys.argv) > 5 else ["today", "one", "exact"]
with open(out, "a") as f:
    for j, (kind, name, w) in enumerate(sample):
        if j % of != k: continue
        d = {"set": kind, "row": name}
        try:
            base = None
            p = problem(kind, w)[0]
            if p.combi_tank_active: d["skip"] = "combi store: planned by the layered group"
            else:
                d["zones"], d["mode"] = 2 if p.two_zone_enabled else 1, p.mixing_valve_mode
                for a in arms:
                    for v in range(int(os.environ.get("VARIANTS","2"))):
                        r, cpu, h, *rest = solve(kind, w, a, v)
                        if base is None: base = (h, *rest)
                        d[f"{a}{v}"] = {"cpu": round(cpu, 2), "obj": float(r.objective_value), "status": str(r.status)[:30], **judge(r, base)}
        except Exception as err:
            d["error"] = f"{type(err).__name__}: {err}"[:300]
        print(json.dumps(d), file=f, flush=True)
