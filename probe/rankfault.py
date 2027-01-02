"""What two faults that no check notices do to the day rank in a house: rankfault.py <tree>. Each fault is applied to a copy of the tree's integration."""
import json, pathlib, shutil, subprocess, sys, tempfile, os
TREE=pathlib.Path(sys.argv[1]); HERE=pathlib.Path(__file__).resolve().parent
BODY='''
import sys; sys.path[:0]=[%r,%r]
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from custom_components.heatpump_optimizer.price_model import DayPrices
Z=ZoneInfo("Europe/Stockholm"); D=datetime(2026,1,15,tzinfo=Z); loc=lambda t:t.astimezone(Z)
rows=lambda f:[{"starts_at":(D+timedelta(hours=h)).isoformat(),"total":f(h)} for h in range(48)]
fee=lambda at:0.6 if 6<=loc(at).hour<22 else 0.2
flat=rows(lambda h:1.0); d=DayPrices(); out=[]
for h in (3,12): now=D+timedelta(hours=h); out.append(round(d.price_now(1.0+fee(now),flat,now,fee,loc)["price_day_rank"],3))
two=rows(lambda h:1.0 if h<24 else 2.0); d=DayPrices(); none=lambda at:0.0
d.price_now(1.0,two,D+timedelta(hours=23,minutes=45),none,loc); nxt=d.price_now(2.0,two,D+timedelta(hours=24,minutes=15),none,loc)["price_day_rank"]
print(out,nxt)
'''
def run(name=None):
    with tempfile.TemporaryDirectory(dir=os.environ["PROBE_TMP"]) as t:
        shutil.copytree(TREE/"custom_components",t+"/custom_components",ignore=shutil.ignore_patterns("__pycache__"))
        if name: subprocess.run([sys.executable,str(HERE/"pmut.py"),t,name],check=True)
        r=subprocess.run([sys.executable,"-c",BODY%(str(TREE/"tests/hastub"),t)],capture_output=True,text=True); return (r.stdout or r.stderr[-300:]).strip()
print("rank at 03:00 and 12:00 of a flat spot day with a grid fee of 0.6 from 06 to 22 and 0.2 at night; rank at 00:15 when today costs twice yesterday, one list")
for n in (None,"one_fee_all_day","held_over_midnight"): print(f"  {n or 'as pushed':20s} {run(n)}")
