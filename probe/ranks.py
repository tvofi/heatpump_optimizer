"""day_rank of each quarter-hour of made days, by price_model.price_now of the tree in HEAD_TREE."""
import json, os, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
sys.path[:0]=[os.environ["HEAD_TREE"], os.environ["HEAD_TREE"]+"/tests"]
try:
    import hastub  # noqa
except Exception: pass
from custom_components.heatpump_optimizer.price_model import price_now
Z=ZoneInfo("Europe/Stockholm"); D0=datetime(2027,1,11,tzinfo=Z)
def hours(f): return [f(h) for h in range(24)]
DAYS={
 "4h at 2.0 (17-21), 20h at 1.0": hours(lambda h: 2.0 if 17<=h<21 else 1.0),
 "two 2h peaks (7-9, 17-19) at 2.0, 20h at 1.0": hours(lambda h: 2.0 if h in (7,8,17,18) else 1.0),
 "1h at 2.0, 23h at 1.0": hours(lambda h: 2.0 if h==18 else 1.0),
 "5h at 2.0 (16-21), 19h at 1.0": hours(lambda h: 2.0 if 16<=h<21 else 1.0),
 "6h at 2.0 (16-22), 18h at 1.0": hours(lambda h: 2.0 if 16<=h<22 else 1.0),
 "8h at 2.0, 16h at 1.0": hours(lambda h: 2.0 if 14<=h<22 else 1.0),
 "day 16h at 2.0, night 8h at 1.0": hours(lambda h: 2.0 if 6<=h<22 else 1.0),
 "1h at 0.9 (3-4), 4h at 2.0 (17-21), 19h at 1.0": hours(lambda h: 0.9 if h==3 else 2.0 if 17<=h<21 else 1.0),
 "flat 1.0": hours(lambda h: 1.0),
 "spot-like, all hours differ": [0.61,0.55,0.52,0.50,0.53,0.66,0.92,1.35,1.48,1.22,1.05,0.97,0.90,0.86,0.89,1.01,1.38,1.77,1.92,1.66,1.24,0.99,0.80,0.69],
}
import inspect
class Owner: pass
OWN=Owner()
RANK=(lambda c,rs,n: price_now(OWN,c,rs,n,lambda at:0.0)) if "owner" in inspect.signature(price_now).parameters else (lambda c,rs,n: price_now(c,rs,n,lambda at:0.0))
out={}
for name,p in DAYS.items():
    rows=[{"total":p[i%24],"starts_at":(D0+timedelta(hours=i)).isoformat()} for i in range(72)]
    seq=[]
    for q in range(0,48*4):
        now=D0+timedelta(minutes=15*q); cur=p[(q//4)%24]
        r=RANK(cur,rows,now)
        seq.append((now.isoformat(),cur,r["price_day_rank"]))
    out[name]=seq
json.dump(out,open(os.environ["PROBE_TMP"]+"/ranks.json","w"))
for n,s in out.items(): print(f"{n:48s} ranks seen: {sorted({round(x[2],4) for x in s[:96]})[:30]}")
