"""The three days of roll.py, each executed schedule walked again by the head's model, and what the state left is worth: the head's own plan of the day after."""
import copy,json,os,sys,glob
T=os.path.expanduser("~/wt-head"); os.chdir(T); sys.path[:0]=[T+"/tests/hastub",T+"/custom_components",T+"/tests"]
import golden,profiles,numpy as np
from dataclasses import replace
from datetime import timedelta
for f in sorted(glob.glob(os.path.expanduser("~/out/roll_*.json"))) if len(sys.argv)<2 else sys.argv[1:]:
    d=json.load(open(f)); ex=d["ex"]; b=golden.make(**copy.deepcopy(d["mk"])); st=replace(b["state"],**{k:float(v) for k,v in d["end"].items()})
    n=96; r=b["optimizer"].optimize(inputs=profiles.solve_inputs(initial_state=st,prices=np.array(b["prices"][:n])*1.1,outdoor_temps=np.array(b["outdoor"][:n])+1,wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=golden.START+timedelta(days=3)))
    paid=sum((a+w)*p*.25 for a,w,p,*_ in ex); rooms=[e[3] for e in ex]; m=d["min_temp"]
    fl=[sum(max(0,m-x)*.25 for x in rooms[96*i:96*i+96]) for i in range(3)]
    kwh=sum((a+w)*.25 for a,w,*_ in ex); sp=sum(a*.25 for a,*_ in ex)
    dh=[e[4] for e in ex if e[4] is not None]
    print(f"{d['kind']:7s} {d['wx']:12s} {d['px']:14s} {d['tree'][3:]:5s} paid {paid:8.2f} then {r.predicted_cost+r.deferred_energy_cost:7.2f} sum {paid+r.predicted_cost+r.deferred_energy_cost:8.2f} kWh {kwh:6.1f} rooms {sp:6.1f} coldest {min(rooms):.2f} mean {np.mean(rooms):.2f} under, K h {sum(fl):.2f} dhw min {min(dh):.1f} dhw<40h {sum(x<40 for x in dh)*.25:.2f} fails {d['fails']}",flush=True)
