import sys, itertools
sys.path[:0]=['tests','tests/hastub','custom_components']
import numpy as np
from datetime import datetime,timedelta,timezone,date
import harness, room_plant as P
from heatpump_optimizer import bare_valves as bv, rooms as r, room_law as rl, coordinator as co
from types import SimpleNamespace as NS
U=timezone.utc; NOW=datetime(2027,1,12,6,40,tzinfo=U)
def rows(f,every=1,n=None,begin=NOW.replace(minute=0)):
    n=n or 200//every
    return [{"datetime":(begin+timedelta(hours=i*every)).isoformat(),"temperature":f((begin+timedelta(hours=i*every)-NOW).total_seconds()/3600)} for i in range(n)]
cold=lambda o:r.coldest_ahead(o,NOW)
# ---- forecast
print("== coarse rows: a frost in a row in hand, how late is it still seen")
for every in (1,3,6):
  for off in range(0,every):
    b=NOW.replace(minute=0)-timedelta(hours=off); last=None; miss=None
    for h in range(150,172):
      o=r.Outlook(8.,rows(lambda t:-20. if t>=h else 8.,every,begin=b),False)
      c=cold(o)
      fr=[ (datetime.fromisoformat(x['datetime'])-NOW).total_seconds()/3600 for x in o.rows if x['temperature']<0]
      if c==8. and fr[0]<168: miss=min(miss or 999,fr[0])
    print(every,"h rows, first",off,"h 40 min old: unseen frost first at", miss and round(miss,2))
print("== other forecasts")
def F(us): return co._plausible_forecast_rows(co._forecast_in_model_units(NS(attributes={"temperature_unit":us}),rows(lambda t:41. if us=="°F" else 5.)))
for n,o in {"Fahrenheit 41 F":r.Outlook(5.,F("°F"),False),"daily rows":r.Outlook(8.,rows(lambda t:8.,24,9),False),"inf":r.Outlook(8.,rows(lambda t:float('inf') if 50<t<51 else 8.),False),"-inf":r.Outlook(8.,rows(lambda t:float('-inf') if 50<t<51 else 8.),False),"text":r.Outlook(8.,rows(lambda t:"8.0"),False),"nan first then value (twin stamp)":r.Outlook(8.,rows(lambda t:8.)+[{"datetime":(NOW+timedelta(hours=40)).isoformat(),"temperature":None}],False),"reading inf":r.Outlook(float('inf'),rows(lambda t:8.),False),"missing stamp on the cold row":r.Outlook(8.,rows(lambda t:8.)+[{"datetime":None,"temperature":-20.}],False),"two rows lost their stamp":r.Outlook(8.,[({**x,"datetime":None} if i in(50,51,52,53) else x) for i,x in enumerate(rows(lambda t:-20. if 49<t<53 else 8.))],False)}.items(): print(n,cold(o))
# ---- random houses against limits written apart
rng=np.random.default_rng(5); good={NOW.date()-timedelta(days=i):True for i in range(1,8)}; bad=[];cnt=0
def proofv(v):
    b=NOW-timedelta(days=3); low=0. if v.kind=="switch" else 25.
    s=lambda b,c:bv.Silence(b,low,b+timedelta(hours=1),100.,False,True,c)
    return v._replace(on_battery=False,proof=bv.Proof(v.entity_id,v.registry_id,True,s(b-timedelta(hours=4),False),s(b,True)))
for _ in range(30000):
    n=int(rng.integers(1,7)); rooms=[];sure=[]
    for i in range(n):
        vs=[]
        for j in range(int(rng.integers(1,4))):
            k=str(rng.choice(["switch","position"])); at=rng.choice([None,0.,25.,74.,75.,100.],p=[.05,.05,.1,.05,.15,.6])
            v=bv.Valve(f"valve.{i}{j}","r",k,at); v=v._replace(accepted=bv.acceptance(v) if rng.random()<.95 else None)
            if rng.random()<.4: v=proofv(v)
            vs.append(v)
        rooms.append(bv.BareRoom(tuple(vs),float(rng.choice([.1,.3,.5,1.])),float(rng.normal(21,2)) if rng.random()>.03 else None,float(rng.choice([.5,3.],p=[.95,.05])),21.,15.,bool(rng.random()<.5)))
    c=rng.choice([None,-25.,-5.01,-5.,1.99,2.,4.99,5.,12.]); oth=int(rng.integers(0,4)); orad=int(rng.integers(0,6))
    h=bv.House(NOW,c,oth,orad,good); O=bv.judge(h,rooms); cnt+=1
    low=[o.opening_pct is not None and min(o.opening_pct)<100. for o in O]
    ordered=[i for i in range(n) if low[i]]
    if not ordered: continue
    for i in ordered:
        for v,p in zip(rooms[i].valves,O[i].opening_pct):
            pr=bv.proven(v,NOW); lim={"switch":0. if pr or(c is not None and c>=5) else 100.,"position":25. if pr or(c is not None and c>=2) else 75.}[v.kind]
            if p<lim-1e-12: bad.append(("far",c,v.kind,p))
    un=lambda rm:any(v.kind=="switch" and not bv.proven(v,NOW) for v in rm.valves)
    # physical: ordered low, or standing low while not ordered open by us (no order)
    stands=[low[i] or (O[i].opening_pct is None and any(v.opening_pct is not None and v.opening_pct<73 for v in rooms[i].valves)) for i in range(n)]
    tot=sum(len(x.valves) for x in rooms)+orad
    shut=sum(len(x.valves) for x,s in zip(rooms,stands) if s and un(x))
    if 2*shut>tot and any(un(rooms[i]) for i in ordered): bad.append(("half",shut,tot))
    if (c is None or c<-5) and 2*sum(stands)>n+oth: bad.append(("rooms",sum(stands),n+oth,c))
    if sum(x.flow_share for x,s in zip(rooms,stands) if not s and all(v.opening_pct is not None for v in x.valves))<1-1e-9: bad.append(("flow",))
from collections import Counter
print("== random houses",cnt,"limit broken",Counter(b[0] for b in bad),bad[:3])
# ---- coldest rooms
print("== coldest room after a stop: 12 h / 7 d / 14 d")
def show(n,pos,out,curve="equal percentage"):
    t=P.stopped(pos,out,curve); print(f"{n:62s} {t[11]:5.1f} {t[167]:5.1f} {t[335]:5.1f}")
S=lambda c:[c]*336
turn=lambda a,b,at:[a]*at+[a+(b-a)*min(1,(i+1)/24) for i in range(336-at)]
show("one valve of four, 25 %, +2",[25,100,100,100],S(2.)); show("one shut of four, +5",[0,100,100,100],S(5.)); show("half shut, +5",[0,0,100,100],S(5.)); show("all 25 %, +2",[25]*4,S(2.))
show("mixed: two shut, two at 25 %, +5",[0,0,25,25],S(5.)); show("mixed: two shut, one 25 %, one open, +5",[0,0,25,100],S(5.)); show("mixed: two shut (+5 ok), one 25, turn to -10 in day 8",[0,0,25,100],turn(5.,-10.,168)); show("half shut, same turn",[0,0,100,100],turn(5.,-10.,168)); show("all 25 %, +2 then -10 in day 8",[25]*4,turn(2.,-10.,168))
show("all 75 %, -25",[75]*4,S(-25.)); show("half 75 % , -25",[75,75,100,100],S(-25.)); show("open -25",[100]*4,S(-25.))
show("proof lost/timer broken: half of proven shut, -25",[0,0,100,100],S(-25.)); show("  the same -5",[0,0,100,100],S(-5.)); show("  all proven shut but one, -5 (not very cold)",[0,0,0,100],S(-5.)); show("  proven position half 25 % -25",[25,25,100,100],S(-25.))
show("coarse rows: shut at +5, frost -10 from hour 163",[0,0,100,100],[5.]*163+[-10.]*173); show("  seen at 168",[0,0,100,100],[5.]*168+[-10.]*168)
