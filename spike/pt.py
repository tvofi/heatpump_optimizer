"""Round 2, in the tree it is run from: PYTHONPATH=tests:tests/hastub python3 pt.py PART JOBS. PART 1 second source and peak guard, 2 outlet limit, 4 a manual Off, n null. Tap when due, SEK a day, charges."""
import json,sys,os
sys.path.insert(0,os.path.dirname(__file__)); import rev as R
from concurrent.futures import ProcessPoolExecutor
H=R.HOUSES; base=dict(R.HOUSES["ext_heat"])
def add(n,vol,t,**st): H[n]=R.H(cfg={"dhw_tank_volume":vol,"dhw_setpoint":52.0,"dhw_min_temperature":38.0 if vol==300. else 40.0},st={"dhw_temperature":t,**st})
for v,t in ((200.,42.),(300.,38.)):
    add(f"plain{int(v)}",v,t); add(f"fire{int(v)}",v,t,external_heat_active=True); add(f"guard{int(v)}",v,t,peak_guard_active=True)
add("fire200_hot",200.,51.,external_heat_active=True)
L={"1":[("met",(n,t,d)) for v in (200,300) for n in (f"plain{v}",f"fire{v}",f"guard{v}") for d in (5.,1.5) for t in (None,45.)]+[("met",("fire200_hot",45.,5.))],
 "2":[("met",(n,t,5.)) for n in ("own300_outlet45","own300_outlet48") for t in (None,42.,43.,44.,44.5,45.,47.,47.5,48.,49.,54.)],
 "4":[("pin",(h,t,x,y,5.0)) for h in ("own200","layered","mixed") for t in (None,45.) for x,y in ((0.,5.),(0.,7.),(3.,7.))],
 "n":[("null",(h,)) for h in H]}
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for f,a,d in ex.map(R.guard,L[sys.argv[1]]):
            print(f,a,json.dumps({k:v for k,v in d.items() if k in("tap","sek","dhw_sek","dhw_kwh","runs","released","error","most","dig","all")}),flush=True)
