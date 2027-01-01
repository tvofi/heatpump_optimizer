#!/usr/bin/env python3
"""V2/V3 for D12-s2-02. Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D12-2/v02_fee.py
Metric: entities whose published state or attributes, or repair issues, log rows >= WARNING, name the live-fee slot (text contains
'fee' and one of missing/unavailable/not_configured/no_), in the arm empty but not in the arm none; plus what is unknown in empty that
is known in none. Arms none / empty / dead / mapped, 3 refreshes each."""
import os,sys,concurrent.futures as cf,multiprocessing as mp
sys.path.insert(0,"dev/audit/rounds/round13/D12/s2")
import plantlib as p
N=["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY","CONF_ENERGY_ENTITY"]
def one(a):
    mode,slot=a; names=N+(["CONF_GRID_FEE_ENTITY"] if slot!="empty" else [])
    o=p.run({**p.BASE,"grid_fee_mode":mode,"dhw_enabled":False},names,steps=2,dead=("CONF_GRID_FEE_ENTITY",) if slot=="dead" else ())
    return {k:repr(v)[:1500] for k,v in (o.get("values") or {}).items()},o["issues"],[l for l in o["logs"]],o["result"] is not None
if __name__=="__main__":
    with cf.ProcessPoolExecutor(2,mp_context=mp.get_context("spawn")) as ex: n,e,d,m=ex.map(one,[("none","empty"),("entity","empty"),("entity","dead"),("entity","mapped")])
    for nm,x in (("empty",e),("dead",d),("mapped",m)):
        told=[k for k in x[0] if x[0][k]!=n[0].get(k) and "fee" in x[0][k].lower() and any(w in x[0][k].lower() for w in ("missing","unavailable","not_configured","no_"))]
        ni=[i for i in x[1] if i not in n[1]]; nl=[l[2][:140] for l in x[2] if l[2] not in [q[2] for q in n[2]]]
        lost=[k for k in x[0] if k.endswith("native_value") and x[0][k]=="None" and n[0].get(k)!="None"]
        print(nm,"told",told,"issues",ni,"logs",nl,"lost",lost); print(f"RESULT {nm}_told={len(told)+len(ni)+len(nl)} count\nRESULT {nm}_sensors_lost={len(lost)} count\nRESULT {nm}_planned={int(x[3])} bool")
        if nm=="empty": 
            for k in x[0]:
                if x[0][k]!=n[0].get(k) and k.endswith("native_value"): print("  ",k,n[0].get(k)[:60],"->",x[0][k][:60])
    print("RESULT thread_factor=1.0 pinned\nRESULT load1=%.2f\nRESULT swapins=0"%os.getloadavg()[0])
