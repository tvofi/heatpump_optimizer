"""The project's seven price days (tests/profiles.py) in SEK and as euro prices (one eleventh), each run twice, with the day rank of the tree in HEAD_TREE.
First step for week.py; needs the packages of tests/requirements-ci.txt, not Home Assistant."""
import json, os, sys
from datetime import datetime, timedelta, timezone
T=os.environ["HEAD_TREE"]; sys.path[:0]=[T+"/tests/hastub",T+"/tests",T+"/custom_components",T]
import numpy as np, profiles
from heatpump_optimizer.price_model import PriceShapeModel
NAMES=("winter_typical","winter_extreme","winter_narrow","winter_moderate","shoulder","summer_typical","summer_negative")
D0=datetime(2026,1,15,tzinfo=timezone.utc); out={}
for cur,f in (("SEK",1.0),("EUR",1/11.0)):
    for n in NAMES:
        p=np.asarray(profiles.prices(n,D0),dtype=float).ravel()[:96]*f
        rows=[{"starts_at":(D0+timedelta(minutes=15*i)).isoformat(),"total":float(p[i%96])} for i in range(192)]
        m=PriceShapeModel(); seq=[]
        for i in range(192):
            at=D0+timedelta(minutes=15*i); c=float(p[i%96]); seq.append((at.isoformat(),round(c,4),m.price_now(c,rows,at,lambda a:0.0)["price_day_rank"]))
        out[f"{cur} {n}"]=seq
json.dump(out,open(os.environ["PROBE_TMP"]+"/week.json","w")); print(len(out),"days")
