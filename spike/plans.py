"""Solve one scenario in the tree it runs in, and replay a stored plan's power on that tree's plant.

python3 plans.py solve <case> <out.json>            solve; store the plan
python3 plans.py replay <case> <plan.json>          the rooms that plan gives on this tree's plant
Run from the root of the tree, PYTHONPATH=tests/hastub:tests"""
import json, os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
import numpy as np
import golden as G
from profiles import solve_inputs
R, F, C = "radiators", "floor", "fan_convectors"
from custom_components.heatpump_optimizer import emitters as E
R, F, C = E.EMITTER_RADIATORS, E.EMITTER_FLOOR, E.EMITTER_FAN_CONVECTORS

def spec_of(case):
    if case in G.SCENARIOS:
        return G.SCENARIOS[case]
    mode, kinds = case.split(":")
    up, low = (kinds.split("/") + [None])[:2] if "/" in kinds else (None, kinds)
    s = {**G.SCENARIOS["valve_storage" if mode == "valve" else "winter_two_zone_dhw"]}
    po = {**s.get("param_overrides", {}) , "upper_floor_emitter": up, "lower_floor_emitter": low}
    if C in kinds:
        po["zone_emitters"] = tuple((z, (E.Emitter(C),)) for z in (("upper", "lower") if up else ("house",)))
        po["lower_floor_emitter"] = R
        po["upper_floor_emitter"] = R if up else None
    return {**s, "two_zone": up is not None, "param_overrides": po}

def main():
    what, case, path = sys.argv[1:4]
    b = G.make(**spec_of(case)); opt = b["optimizer"]; p = opt.model.params
    n = len(b["prices"])
    if what == "solve":
        r = opt.optimize(inputs=solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
                         precipitation=b["rain"], solar_radiation=b["solar"], start_time=G.START))
        out = {k: [float(x) for x in np.ravel(getattr(r, k))] if getattr(r, k) is not None and len(np.ravel(getattr(r, k))) else [] for k in
               ("power_schedule", "buffer_temp_trajectory", "room_temp_trajectory", "upper_temp_trajectory", "lower_temp_trajectory")}
        out.update(cost=float(r.predicted_cost), base=float(r.baseline_cost), status=r.status)
        json.dump(out, open(path, "w"))
    else:
        out = json.load(open(path)); st, temps, tank = b["state"], [], []
        for k in range(n):
            st = opt.model.simulate_step(st, out["power_schedule"][k], float(b["outdoor"][k]), wind_speed=float(b["wind"][k]), precipitation=float(b["rain"][k]),
                                         solar_radiation=float(b["solar"][k]), dt_hours=0.25, hour_of_day=(k / 4) % 24)
            temps.append(min(st.upper_floor_temperature, st.lower_floor_temperature) if p.two_zone_enabled else st.room_temperature); tank.append(st.buffer_tank_temperature)
        out = {"room_temp_trajectory": temps, "buffer_temp_trajectory": tank, "cost": float("nan"), "base": float("nan"), "power_schedule": out["power_schedule"], "status": "replay"}
    b_ = out["buffer_temp_trajectory"] or [0.0]; rooms = out["room_temp_trajectory"]
    print(f"{what:6} {case:34} kwh={sum(out['power_schedule'])/4:6.2f} cost={out['cost']:7.3f} base={out['base']:7.3f} tank={min(b_):5.1f}..{max(b_):5.1f} "
          f"mean={np.mean(b_):5.1f} coldest room={min(rooms):6.2f} mean={np.mean(rooms):6.2f} {out['status']}", flush=True)
main()
