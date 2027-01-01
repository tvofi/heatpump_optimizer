"""Reviewer: solved plans of houses the designer did not solve, and of the first hours after updating. New tree only (emitters_rated = today's figure).
Each row: belief -> plan; replay with the nameplate true and with the first figure true. hours.py <set>"""
import os,sys,time
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub"),os.path.join(os.getcwd(),"tests")]
from concurrent.futures import ProcessPoolExecutor
import numpy as np, golden as G
from profiles import solve_inputs
from custom_components.heatpump_optimizer import emitters as E, zone_groups as Z
R,F=E.EMITTER_RADIATORS,E.EMITTER_FLOOR
L=lambda *k:("house",tuple(E.Emitter(x) for x in k))
RF=dict(two_zone_enabled=True,upper_floor_emitter=R,lower_floor_emitter=F); ONE=dict(two_zone_enabled=False,upper_floor_emitter=None)
K={"RF":RF,"1R":dict(ONE,lower_floor_emitter=R),"1F":dict(ONE,lower_floor_emitter=F),"1 R+F":dict(ONE,lower_floor_emitter=F,zone_emitters=(L(R,F),)),"combi RF":dict(RF,one_store=True),"combi 1F":dict(ONE,lower_floor_emitter=F,one_store=True),
"groups RF":dict(RF,g=1),"groups FF":dict(RF,upper_floor_emitter=F,g=1)}
def plant(kind,kw,loss,tank,belief):
 h=dict(K[kind]); g=h.pop("g",0)
 po={**h,"heat_loss_coefficient":loss,"upper_floor_heat_loss":loss/2,"lower_floor_heat_loss":loss/2,"max_electrical_power":kw,"valve_flow_written":True,**belief}
 b=G.make(**{**G.SCENARIOS["valve_storage_smart_write"],"two_zone":h["two_zone_enabled"],"param_overrides":po,"state_overrides":{"buffer_tank_temperature":tank}})
 if g:
  p=b["optimizer"].model.params; from dataclasses import replace; p=replace(p,zone_groups=Z.legacy_zone_groups(p)); assert p.nzone_active; c0=b['optimizer'].config; b['optimizer']=type(b['optimizer'])(type(b['optimizer'].model)(p),c0); from custom_components.heatpump_optimizer.zone_solver import zone_comforts; c=b['optimizer'].config; c.zones=zone_comforts(p.zone_groups); b['state'].zone_temperatures=(21.,21.); b['state'].zone_slab_temperatures=(22.,22.)
 return b
def rooms(st,two): return min(map(float,st.zone_temperatures)) if st.zone_temperatures else min(float(st.upper_floor_temperature),float(st.lower_floor_temperature)) if two else float(st.room_temperature)
def hi(st,two): return max(map(float,st.zone_temperatures)) if st.zone_temperatures else max(float(st.upper_floor_temperature),float(st.lower_floor_temperature)) if two else float(st.room_temperature)
def job(a):
 kind,kw,loss,tank,shift,name,belief,truths=a; t0=time.time()
 try:
  b=plant(kind,kw,loss,tank,belief); two=K[kind]["two_zone_enabled"]; out=np.asarray(b["outdoor"],float)+shift; n=len(out)
  r=b["optimizer"].optimize(inputs=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=out,wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=G.START))
  P=[float(x) for x in r.power_schedule]; prom=min(map(float,r.room_temp_trajectory)); tk=[float(x) for x in r.buffer_temp_trajectory]
  row=f"{kind:9} {kw:.0f} kW {loss} start tank {tank:.0f} believes {name:9} | kWh {sum(P)/4:5.1f} first 3 h {sum(P[:12])/4:4.1f} cost {float(r.predicted_cost):6.1f} tank max {max(tk):4.1f} promised(model) {prom:5.2f}"
  for tn,tb in (("self",belief),)+truths:
   q=plant(kind,kw,loss,tank,tb); st=q["state"]; lo=[];h=[]
   for k in range(n):
    st=q["optimizer"].model.simulate_step(st,P[k],float(out[k]),wind_speed=float(b["wind"][k]),precipitation=float(b["rain"][k]),solar_radiation=float(b["solar"][k]),dt_hours=.25,hour_of_day=(k/4)%24)
    lo.append(rooms(st,two));h.append(hi(st,two))
   row+=f" | {tn}: 6h {min(lo[:24]):5.2f} day {min(lo):5.2f} max {max(h):5.2f} end {lo[-1]:5.2f}"
  return row+f" ({time.time()-t0:.0f}s)"
 except Exception as e:
  import traceback; return f"{kind} {name} ERR {traceback.format_exc()[-400:]}"
T=(("nameplate",{"emitters_rated":True}),("first",{}))
def jobs(w):
 if w=="kinds":
  for k in ("1 R+F","combi RF","combi 1F","groups RF","groups FF"):
   for c in ((5.,.15),(3.,.25)):
    for nm,b in (("today",{"emitters_rated":True}),("new",{})): yield (k,*c,32.,-4.,nm,b,T)
 if w=="groups":
  for k in ("groups RF","groups FF"):
   for nm,b in (("today",{"emitters_rated":True}),("new",{})): yield (k,5.,.15,32.,-4.,nm,b,T)
 if w=="cap":
  for nm,b in (("today",{"emitters_rated":True}),("new",{})): yield ("1F",5.,.30,32.,-5.,nm,b,T)
 if w=="hour":
  for k in ("RF","1R","1F"):
   for s in (26.,32.):
    for nm,b in (("today",{"emitters_rated":True}),("new",{})): yield (k,5.,.15,s,-4.,nm,b,T)
 if w=="ramp":
  for k,first in (("1R",7.63),("RF",None)):
   if first:
    for part in (.25,.5,.75): yield (k,5.,.15,26.,-4.,f"ramp {part}",{"emitter_output":(("house",first**(1-part)),)},T)
   else:
    for part in (.25,.5,.75): yield (k,5.,.15,26.,-4.,f"ramp {part}",{"emitter_output":(("upper",(0.583/0.0757)**(1-part)),("lower",(0.583/0.254)**(1-part)))},T)
 if w=="strong":
  for s,bs in ((4.,(4.12,1.996)),(2.,(2.057,1.627))):
   for b in bs: yield ("1R",5.,.15,32.,-4.,f"{b} of {s}",{"emitter_output":(("house",b),)},(("truth",{"emitter_output":(("house",s),)}),))
if __name__=="__main__":
 with ProcessPoolExecutor(4) as ex:
  for row in ex.map(job,[j for w in sys.argv[1:] for j in jobs(w)]): print(row,flush=True)
