"""D16-s1-79, through the real coordinator. Own metric: switch.circ turn_on calls and minutes on, on the hot-water-only steps of a real solve adopted by the coordinator's own _cut_action, with and
without a heat-curve output configured; and the same with the plan's displace schedule zeroed. Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-1/v_loop2.py"""
from vlib import *
from golden import SCENARIOS, make, START
from profiles import solve_inputs
for n in ("winter_single_dhw","summer_dhw_only"):
    b=make(**SCENARIOS[n]); r=b["optimizer"].optimize(inputs=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=START))
    r.timestamps=[T0+timedelta(minutes=15*i) for i in range(len(r.timestamps))]
    for zero in(False,True):
        c=coord(r,room=22.0,outdoor=10,extra={"space_circulation_pump_entity":"switch.circ"},ents={"switch.circ":FakeState("on")}); keep=r.displace_schedule
        if zero: r.displace_schedule=[0.0]*len(keep)
        k={"dhw_only":0,"on":0,"idle":0,"idle_on":0}; d=[]
        for t in r.timestamps:
            dt_util.freeze(t); s=len(c.hass.services.calls)
            async def go(): await c._update_current_state(); c._cut_action(); await c._async_drive_pumps()
            asyncio.run(go()); deliver(c,s); a=c._current_action
            q="dhw_only" if a.get("mode")=="hot_water" else "idle" if not a.get("heat_pump_on") else None
            if q: k[q]+=1; k["on" if q=="dhw_only" else "idle_on"]+=st(c,"switch.circ")=="on"; d.append(round(a.get("displace_value") or 0,1))
        r.displace_schedule=keep; out(f"79_coord_{n}_{'displace_zeroed' if zero else 'as_solved'}",k,f"steps of 15 min; displace on those steps {sorted(set(d))[:6]}")
# indoor half of -74: how far under the plan must the room be before the idle step's written room set-point calls for heat
    idle=[i for i in range(len(r.power_schedule)) if r.power_schedule[i]<1e-6 and r.dhw_power_schedule[i]<1e-6]
    for err in(0,.25,.5,1.0): out(f"74_indoor_{n}_idle_steps_calling_heat_room_{err}K_under_plan",sum(r.optimal_setpoints[i]>r.room_temp_trajectory[i]-err for i in idle),f"of {len(idle)}")
foot()
