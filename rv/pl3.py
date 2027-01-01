"""Reviewer: solve a one-zone radiator valve house whose LEARNED loss is s times the configured one; replay on a plant whose radiators are sized for the true loss.
pl.py solve|replay <s> <bufmax> <out_shift> <json>"""
import os,sys,json,time
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub"),os.path.join(os.getcwd(),"tests")]
from dataclasses import replace
import numpy as np, golden as G
from profiles import solve_inputs
from custom_components.heatpump_optimizer import emitters as E
what,s,bm,sh,path,kind,loss,kw,truth=sys.argv[1],*map(float,sys.argv[2:5]),*sys.argv[5:7],*map(float,sys.argv[7:10])
po={**G.SCENARIOS["valve_storage"].get("param_overrides",{}),"upper_floor_emitter":None,"lower_floor_emitter":kind,"heat_loss_coefficient":loss,"max_electrical_power":kw,"house_heat_loss_scale":s,"buffer_max_temp":bm}
if (what=="replay" or os.environ.get("IDEAL")=="1") and truth>0: po["emitter_output"]=(("house",truth),)
b=G.make(**{**G.SCENARIOS["valve_storage"],"two_zone":False,"param_overrides":po}); opt=b["optimizer"]; n=len(b["prices"]); out=np.asarray(b["outdoor"],float)+sh
if what=="solve":
    t=time.time(); r=opt.optimize(inputs=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=out,wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=G.START))
    P=[float(x) for x in r.power_schedule]; room=[float(x) for x in r.room_temp_trajectory]; tank=[float(x) for x in r.buffer_temp_trajectory]
    json.dump(P,open(path,"w")); extra=f"cost={r.predicted_cost:.2f} {r.status} {time.time()-t:.0f}s"
else:
    P=json.load(open(path)); st=b["state"]; room=[];tank=[]
    for k in range(n):
        st=opt.model.simulate_step(st,P[k],float(out[k]),wind_speed=float(b["wind"][k]),precipitation=float(b["rain"][k]),solar_radiation=float(b["solar"][k]),dt_hours=.25,hour_of_day=(k/4)%24)
        room.append(st.room_temperature);tank.append(st.buffer_tank_temperature)
    extra="cost=%.2f"%sum(p*float(c)/4 for p,c in zip(P,b["prices"]))
print(f"{what:6} s={s} bufmax={bm:.0f} out={out.min():.0f}..{out.max():.0f} kwh={sum(P)/4:6.2f} tank={min(tank):.1f}..{max(tank):.1f} room min={min(room):.2f} mean={np.mean(room):.2f} {extra}",flush=True)
