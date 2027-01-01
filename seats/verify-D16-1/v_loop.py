"""D16-s1-79. Own metric: over real solves, steps/day where the loop pump runs on a hot-water-only step ONLY because of the heat_pump_on clause, with the plan's own displace value.
Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-1/v_loop.py"""
from vlib import *
from heatpump_optimizer import pump_schedule
from golden import SCENARIOS, make, START
from profiles import solve_inputs
for n in [k for k in SCENARIOS if "dhw" in k or "summer" in k][:10]:
    try: b=make(**SCENARIOS[n])
    except Exception as e: print(n,e); continue
    o=b["optimizer"]; r=o.optimize(inputs=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=START))
    dt=(r.timestamps[1]-r.timestamps[0]).total_seconds()/3600; c={"dhw_only":0,"of_them_displace0":0,"only_by_clause":0,"only_by_clause_if_displace0":0,"idle":0,"idle_loop_off":0,"idle_loop_off_if_displace0":0}
    for t in r.timestamps:
        a=o.get_current_action(r,t); F=lambda act:pump_schedule.space_pump_follows(r,act,t,dt,[(21.5,19.0)],8.0)[0]; z={**a,"displace_value":0.0}
        if a["mode"]=="hot_water":
            c["dhw_only"]+=1; c["of_them_displace0"]+=abs(a.get("displace_value") or 0)<=.01
            c["only_by_clause"]+=F(a) and not F({**a,"heat_pump_on":False}); c["only_by_clause_if_displace0"]+=F(z) and not F({**z,"heat_pump_on":False})
        elif not a["heat_pump_on"]: c["idle"]+=1; c["idle_loop_off"]+=not F(a); c["idle_loop_off_if_displace0"]+=not F(z)
    out("79_"+n,c,f"steps of {len(r.timestamps)}")
foot()
