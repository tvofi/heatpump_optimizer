"""D16-s1-01 and -74. Own metric: tank energy (K of tank rise) a simple thermostat pump adds on steps a REAL solve books 0/0, over its first 24 h:
the pump charges when the mode serves hot water and tank < written set-point - 5 K, up to the set-point (+6 K per 15 min); tank loses 0.4 K/h and draws
12 K at 07 and 19 h. Also, for the indoor half of -74: idle steps of the real solve whose planned set-point calls for heat (above the planned room).
Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-1/v_idle.py . Perturbation: supply None gates the tank (one-line production edit in memory)."""
from vlib import *
from golden import SCENARIOS, make, START
from profiles import solve_inputs
import numpy as np
def solve(name):
    b=make(**SCENARIOS[name]); return b["optimizer"].optimize(inputs=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=START))
plans={n:solve(n) for n in ("winter_single_dhw","summer_dhw_only","winter_two_zone_dhw") if n in SCENARIOS}
for n,r in plans.items():
    dtm=(r.timestamps[1]-r.timestamps[0]).total_seconds()/60; idle=[i for i in range(len(r.power_schedule)) if r.power_schedule[i]<1e-6 and r.dhw_power_schedule[i]<1e-6]
    above=[r.optimal_setpoints[i]-r.room_temp_trajectory[i] for i in idle]
    out(f"{n}_idle_steps",len(idle),f"of {len(r.power_schedule)} ({dtm:g} min)"); out(f"{n}_idle_steps_setpoint_above_planned_room",sum(a>0.05 for a in above),f"count (max {max(above or [0]):.2f} K)")
def run(r,options,mode,switch=None,unit="flow",gate=False):
    space=[float(x) for x in r.power_schedule]; dhw=[float(x) for x in r.dhw_power_schedule]; step=int((r.timestamps[1]-r.timestamps[0]).total_seconds()/60)
    p=plan(space,dhw,[float(x) for x in r.optimal_setpoints],step,[float(x) for x in r.room_temp_trajectory]); pos=[x for x in space+dhw if x>1e-6]; p.duty_floor_kw=min(pos)
    c=coord(p,options,mode,switch,unit,water=(10,30,.5) if unit=="indoor" else (20,60,.5)); tank=48.0; on=False; idleK=planK=otherK=0.0; asked=0
    for m in range(0,24*60,5):
        i=m//step
        if m in(7*60,19*60): tank-=12
        tank-=0.4/12; c.hass.states.get("sensor.tank").state=f"{tank:.2f}"; apply(c,T0+timedelta(minutes=m))
        sp=float(st(c,"number.dhw")); ok=serves(st(c,"select.mode"))[1]
        on = ok and tank<sp and (on or tank<sp-5)
        idle=space[i]<1e-6 and dhw[i]<1e-6; asked+=5*(idle and ok and tank<sp-5)
        if on:
            tank+=2.0
            if idle: idleK+=2
            elif dhw[i]>1e-6: planK+=2
            else: otherK+=2
    return idleK,planK,otherK,asked
src=PA.supply_on
for n,r in plans.items():
    for tr,o,m in (("tuya",TUYA,"Heating + DHW"),("modbus",MODBUS,"Heat + DHW")):
        a=run(r,o,m); b=run(r,o,m,"on"); u=run(r,o,"unknown","on")
        import inspect
        text=inspect.getsource(PA._idle_row).replace("bool (supply_on(inp) and","bool (supply_on(inp) is not False and"); assert "is not False" in text
        ns=dict(PA.__dict__); exec("from __future__ import annotations\n"+text,ns)
        with mock.patch.object(PA,"_idle_row",ns["_idle_row"]): f=run(r,o,m)
        out(f"{n}_{tr}_noswitch_tankK_on_idle/plan/heat-only",a,"K,K,K,min asked"); out(f"{n}_{tr}_switch_on",b,"same"); out(f"{n}_{tr}_perturbed",f,"same"); out(f"{n}_{tr}_mode_starts_unknown_switch_on",u,"same")
foot()
