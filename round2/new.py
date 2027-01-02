"""Round 2 review, own measurements. A: source or guard on, a wish far ahead. B: the same in combi stores and with disinfection due. G: the guard's hour when it is the cheapest."""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rev as R, pt
import numpy as np
from concurrent.futures import ProcessPoolExecutor
E="06:30-08:00, 17:00-22:00"
def own(t,**st): return R.H(cfg={"dhw_windows":E,"dhw_tank_volume":200.,"dhw_setpoint":52.,"dhw_min_temperature":42.},st={"dhw_temperature":t,**st})
for t in (44.,46.,49.):
    for n,f in (("plain",{}),("fire",{"external_heat_active":True}),("guard",{"peak_guard_active":True})): R.HOUSES[f"{n}{int(t)}"]=own(t,**f)
for h in ("layered","mixed07","tankintank_two","hygiene_tonight","own500_two"):
    s=dict(R.HOUSES[h]); s["st"]={**s["st"],"external_heat_active":True}; R.HOUSES[h+"+fire"]=s
def near(st,s):
    s["prices"]=s["prices"].copy(); s["prices"][:4]=0.5*s["prices"][:20].min(); return st,s
def one(j):
    part,h,tap,due,x=j
    try:
        kw={}
        if x in("cheapnow","cheapnow_wait"): kw["tweak"]=near
        if x=="cheapnow_wait": kw["off"]=lambda n,s:(np.arange(n)<4)
        g=R.solve(h,tap,due,**kw); d=R.rows(*g[:5],due=due); q=np.asarray(g[4].dhw_power_schedule,float)
        return j,dict(tap=d["tap"],dhw_sek=d["dhw_sek"],sek=d["sek"],kwh_2h=round(float(q[:8].sum()*.25),2),kw_1h=round(float(q[:4].mean()),2),runs=d["runs"],dig=d["dig"])
    except Exception as e: return j,repr(e)[:300]
L={"A":[("A",f"{n}{t}",w,17.,"") for t in (44,46,49) for n in("plain","fire","guard") for w in(None,45.,"full")],
"B":[("B",h+f,w,d,"") for h in("layered","mixed07","tankintank_two","hygiene_tonight","own500_two") for f in("","+fire") for w,d in((None,5.),(45.,5.),(45.,1.5))],
"G":[("G",h,w,5.,x) for h in("plain200","guard200","guard300") for w in(None,45.) for x in("cheapnow","cheapnow_wait")]}
if __name__=="__main__":
    with ProcessPoolExecutor(1) as ex:
        for j,d in ex.map(one,L[sys.argv[1]]): print(*j[1:],json.dumps(d),flush=True)
