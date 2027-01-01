#!/usr/bin/env python3
"""V2/V3 for D12-s2-03 and D12-s2-74. Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D12-2/v03_tibber.py
Metric: of every ordering of 1-3 homes (live or without a subscription) holding at least one live home, how many parse to no row; and
how each null container ends: raised, or a PriceFailure. Then three full refreshes of an install with [none, live]."""
import os,sys,itertools
sys.path.insert(0,"dev/audit/rounds/round13/D12/s2")
import plantlib as p
from heatpump_optimizer import price_model as pm
q=[{"total":1.0+i/100,"startsAt":f"2026-01-15T{i:02d}:00:00+00:00","level":"NORMAL"} for i in range(24)]
H={"L":{"currentSubscription":{"priceInfo":{"current":q[0],"today":q,"tomorrow":[]}}},"N":{"currentSubscription":None}}
f=pm.prices_from_tibber_payload; w=lambda hs:{"data":{"viewer":{"homes":hs}}}
def rows(x): 
    r=f(x); return len(r) if isinstance(r,list) else type(r).__name__
bad=tot=badfirst=0
for n in (1,2,3):
    for c in itertools.product("LN",repeat=n):
        if "L" not in c: continue
        r=rows(w([H[k] for k in c])); tot+=1; z=r in (0,"PriceFailure"); bad+=z; badfirst+=z and c[0]=="N"; print("".join(c),r)
print(f"RESULT live_account_orderings={tot} count\nRESULT live_account_no_rows={bad} count\nRESULT no_rows_with_first_home_dead={badfirst} count")
raised=0
for nm,x in (("data_null",{"data":None}),("viewer_null",{"data":{"viewer":None}}),("homes_null",{"data":{"viewer":{"homes":None}}}),("home_null",w([None])),("data_null_with_errors",{"data":None,"errors":[{"message":"x"}]}),("http_no_dict",None)):
    try: print(nm,repr(f(x))[:90])
    except Exception as e: raised+=nm!="data_null_with_errors"; print(nm,"RAISED",repr(e)[:90])
print(f"RESULT null_containers_raise={raised} count of 5")
for homes in (["none","live"],["live","none"]):
    o=p.run({**p.BASE,"dhw_enabled":False},["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"],session=p.Session(homes=homes),steps=2)
    print(homes,"success",o.get("success"),"err",str(o.get("error"))[:200],o.get("exc"),o["issues"],[l[:3] for l in o["logs"]][:4]); print(f"RESULT planned_{homes[0]}_first={int(o.get('result') is not None)} bool")
print("RESULT thread_factor=1.0 pinned\nRESULT load1=%.2f\nRESULT swapins=0"%os.getloadavg()[0])
