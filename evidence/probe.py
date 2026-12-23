import sys; sys.path[:0]=["tests/hastub","tests","."]
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
import importlib
P="custom_components.heatpump_optimizer."
d=importlib.import_module(P+"drift"); c=importlib.import_module(P+"coordinator"); m=importlib.import_module(P+"manual_plan"); s=importlib.import_module(P+"plan_step"); w=importlib.import_module(P+"wood_fuel")
n=datetime(2026,1,2,3,4,5); a=n.replace(tzinfo=timezone.utc)
print("iso naive kept naive", c._stored_isoformat(n.isoformat(),None)==n, "aware", c._stored_isoformat(a.isoformat(),None)==a, "bad", c._stored_isoformat("x",a), "overflow", c._stored_isoformat("0001-01-01T00:00:00+05:00",a), "nonstr kept", c._stored_isoformat(None,a) is a)
print("identity", m._coerce_awareness(n,n) is n, m._coerce_awareness(a,a) is a)
bad=tot=0; WT=next(iter(w.WOOD_KWH_M3)); WP=next(iter(w.WOOD_KWH_M3[WT]))
for z in ["Europe/Stockholm","America/New_York","Australia/Lord_Howe","Pacific/Apia","Asia/Kathmandu"]:
  Z=ZoneInfo(z)
  for base in [datetime(2026,3,28,20,tzinfo=timezone.utc),datetime(2026,10,24,20,tzinfo=timezone.utc),datetime(2026,11,1,0,tzinfo=timezone.utc),datetime(2026,3,8,0,tzinfo=timezone.utc),datetime(2026,4,4,10,tzinfo=timezone.utc)]:
    for cnt in (1,2,3,40):
      u=[base+timedelta(minutes=15*i) for i in range(cnt)]; loc=[x.astimezone(Z) for x in u]
      for k in range(-3,15*cnt+20,4):
        t=base+timedelta(minutes=k)
        exp=(t-base)//timedelta(minutes=15)
        for ls in (None,timedelta(minutes=15)):
          e=exp if 0<=exp<cnt else None
          if cnt==1 and ls is None: continue
          got=s.covering_index(loc,t.astimezone(Z),lone_span=timedelta(minutes=15),last_span=ls)
          tot+=1; bad+=got!=e
print("covering_index lookups",tot,"wrong",bad)
Z=ZoneInfo("Europe/Stockholm"); bad=tot=0
for day in (datetime(2026,3,28,22,tzinfo=timezone.utc),datetime(2026,10,24,22,tzinfo=timezone.utc),datetime(2026,7,1,tzinfo=timezone.utc)):
  ts=[(day+timedelta(minutes=15*i)).astimezone(Z) for i in range(24)]
  for i in range(0,20):
    for L in (1,3):
      sl=[{"liters":4.0,"start":ts[i].isoformat(),"end":ts[i+L].isoformat()}]
      o=w.wood_slots_to_kw(sl,ts,0.25,WT,WP,75.0)
      on=[j for j,v in enumerate(o) if v>0]; tot+=1; bad+=on!=list(range(i,i+L))
print("wood_slots_to_kw slots",tot,"wrong",bad)
# extremes: whatever the offset, never raises
for t in ("9999-12-31T23:59:59.999999-05:00","9999-12-31T23:59:59.999999+00:00","0001-01-01T00:00:00+00:00","0001-01-01T00:00:00+14:00"):
  print(t, d.stored_instant(t), d.comparable_ts(t,a))
