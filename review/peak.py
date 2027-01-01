"""Reviewer's own peak and fee checks; runs on the base and the prototype."""
import sys, random
sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from heatpump_optimizer import ledger as L
from heatpump_optimizer.tariff import CapacityTariff, PeakTracker
Z=ZoneInfo("Europe/Stockholm"); U=timezone.utc
def brute(samples,w,k):
    """Billed peak per month straight from the samples: mean per window, best per day, k best days."""
    from heatpump_optimizer.tariff import _window_slot
    win={}
    for t,kw in samples: win.setdefault(_window_slot(t,w).isoformat(),[]).append(kw)
    day={}
    for s,v in win.items(): day[s[:10]]=max(day.get(s[:10],0),sum(v)/len(v))
    out={}
    for d,kw in day.items(): out.setdefault(d[:7],[]).append(kw)
    return {m:sum(sorted(v)[::-1][:k])/min(k,len(v)) for m,v in out.items()}
def run(seed,w):
    """Random cycle phase across a month end, meter events between, restarts; the receipt is what the ledger held at the freeze."""
    r=random.Random(seed); tar=CapacityTariff(enabled=True,price_per_kw=1.,peaks_averaged=3,window_minutes=w)
    pt,led,rep,S=PeakTracker(),L.MonthlyLedger(),{},[]
    t=datetime(2026,r.choice((10,12,3)),r.choice((28,29)),r.randint(0,23),r.randint(0,59),tzinfo=Z).astimezone(U); end=t+timedelta(days=6); prev=None
    while t<end:
        now=t.astimezone(Z)
        if prev is not None:
            whens=[prev]; nm=(prev.replace(day=1)+timedelta(days=32)).replace(day=1,hour=0,minute=0,second=0,microsecond=0)
            if nm.astimezone(U)<t: whens.append(nm)
            for when in whens:
                if hasattr(pt,"close_ended"): pt.close_ended(tar,when)
                for m,kw in pt.billing_statements(tar): led.book_capacity(m,kw,1.)
                led.add(when,"spot",kwh=1,sek=1)
                rep,_=L.roll_receipts(led,rep,L.month_key(when),lambda m:{"cap":led.line(m,"capacity")["sek"]})
        kw=r.uniform(0,10); pt.observe(now,kw,tar); S.append((now,kw)); prev=now
        if r.random()<.1: pt=PeakTracker.from_dict(pt.as_dict())
        t+=timedelta(minutes=r.choice((15,30,30,45)))
    b=brute(S,w,3); m=min(b); return abs(rep[m]["cap"]-b[m])
for w in (15,60,120): 
    g=[run(s,w) for s in range(120)]; print(f"window {w:3d}: 120 month ends, receipt off by more than 0.01 in {sum(x>.01 for x in g)}, worst {max(g):.3f} kW")
def clock(path,wrongkw=2.):
    tar=CapacityTariff(enabled=True,price_per_kw=1.); pt=PeakTracker()
    for m,d,kw in ((11,13,5.),(11,14,5.5),(11,15,6.),(12,13,8.),(12,14,7.),(12,15,6.)):
        for h,x in ((10,kw),(11,0.)): pt.observe(datetime(2026,m,d,h,tzinfo=Z),x,tar)
    for p in path: pt.observe(datetime(*p,10,tzinfo=Z),wrongkw,tar)
    for h in (10,11): pt.observe(datetime(2026,12,16,h,tzinfo=Z),1.,tar)
    return round(dict(pt.billing_statements(tar)).get("2026-12",0),2)
for n,p in {"none":[],"November":[(2026,11,30)],"1970":[(1970,1,1)],"1970 then November":[(1970,1,1),(2026,11,30)],"January then 1970":[(2027,1,3),(1970,1,1)]}.items(): print(f"clock {n:20s} December billed {clock(p)}")
r=random.Random(3); worst=0.
for _ in range(3000):
    pv=r.random()<.7; ex=r.choice((0.,.3,-.1)) if pv else None
    ps=tuple(L.Piece(r.uniform(.1,.5),None if (n:=0) else r.uniform(-.5,3),r.choice((0.,.2,.8,-.1)),None,r.uniform(0,6) if pv else None) for _ in range(r.randint(1,4)))
    blind=r.random()<.5
    if blind: ps=tuple(p._replace(spot=None) for p in ps)
    draw=r.uniform(.1,5); H=sum(p.hours for p in ps); E=draw*H
    part=L.SettledPart(datetime(2026,1,1,tzinfo=U),H,*( L._mean_of([p[i] for p in ps],[p.hours for p in ps]) for i in (1,2,3)),ps)
    led=L.MonthlyLedger(); L.book_metered(led,part,L.Metered(E,0.,0.,("",0.),draw),1.,{"pv_export_price":ex})
    want=sum(p.hours*max(draw-(p.surplus or 0.),0.)*p.fee for p in ps)
    worst=max(worst,abs(led.line("2026-01","grid_fee")["sek"]-want))
print(f"fee against the plain sum over the pieces, 3000 draws: worst {worst:.6f}")
