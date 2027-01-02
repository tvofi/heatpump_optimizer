"""The month row against the raw hours: DST days, a program-off day, restarts, fee on some hours, no peak fee (the fee never enters the saving).
Run from a tree's root."""
import sys,json,random; sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from heatpump_optimizer import ledger as L
Z=ZoneInfo("Europe/Stockholm"); U=timezone.utc
def month(seed,y,m,off_mode,now_day=None,surplus=False,wood=False):
    rng=random.Random(seed); led=L.MonthlyLedger(); t=datetime(y,m,1,tzinfo=Z).astimezone(U)
    end=(datetime(y,m,28,tzinfo=Z)+timedelta(days=6)).replace(day=1).astimezone(U); stop=end if now_day is None else datetime(y,m,now_day,tzinfo=Z).astimezone(U)
    bk=bs=ak=as_=pk=st=cf=0.; cops=[]; n=0; offday=rng.randrange(3,20); bias=rng.uniform(.8,1.2); cold=rng.uniform(-.6,.9)
    while t<stop:
        l=t.astimezone(Z); spot=rng.uniform(-.3,3); fee=.6 if 7<=l.hour<19 else .2; p=spot+fee
        if off_mode!="none" and offday<=l.day<offday+(1 if off_mode=="day" else 6):
            pend={"power":1.5}; kw=1.5   # the program off: no thermostat figure, the pump runs by itself
        else:
            b=max(0,rng.gauss(2,.6)); a=max(0,rng.gauss(1.8,1)); kw=a*bias; cop=rng.uniform(2.5,4); s=rng.uniform(-1,1)
            pend=dict(power=a,baseline_kw=b,stored_kw_th=s,comfort_kw=cold*rng.random(),steady_cop=cop)
            bk+=b*.5; bs+=b*.5*p; ak+=kw*.5; as_+=kw*.5*p; pk+=a*.5; st+=s*.5; cf+=pend["comfort_kw"]*.5*p; cops.append(cop)
        sp=rng.choice([0.,0.,1.,4.]) if surplus else None
        led.observe_spot_and_settle_savings(l,spot,{**pend,"paid_pieces":((.5,p,None),),"grid_fee":fee},kw*.5,.5)
        n+=1; t+=timedelta(minutes=30)
        if n%97==0: led=L.MonthlyLedger.from_dict(json.loads(json.dumps(led.as_dict())))
    now=(datetime(y,m,28,tzinfo=Z)+timedelta(days=8)) if now_day is None else stop.astimezone(Z)
    row=L.build_savings_row(led,f"{y}-{m:02d}",now); cal=ak/pk
    want=cal*(bs+st/(sum(cops)/len(cops))*as_/ak)-as_
    return row,want
def parts(r): return round(r["cheaper_hours_sek"]+r["cooler_rooms_sek"]+r["less_energy_sek"]+r["stored_heat_sek"],2)
for label,(y,m) in {"October, 25-hour day":(2026,10),"March, 23-hour day":(2027,3),"November":(2026,11)}.items():
    for off in ("none","day","six days"):
        over=under=gap=0.; capped=0
        for seed in range(12):
            r,w=month(seed,y,m,off); d=r["savings_sek"]-w; over=max(over,d); under=min(under,d)
            if "cooler_rooms_sek" in r: gap=max(gap,abs(parts(r)-r["savings_sek"]))
        print(f"closed {label:22} off {off:8}: shown above {over:.3f}, below {under:.3f}, parts' gap {gap:.2f}",flush=True)
for off in ("none","six days"):
    rows=[month(s,2026,10,off,26) for s in range(6)]
    rep=[(round(r["savings_sek"],1),round(w,1),round(r["savings_sek"]/w,3)) for r,w in rows]
    print("open October on the 26th, off",off,": (shown for the month, settled so far, ratio)",rep)
r=month(1,2026,11,"none",1+0)[0] if False else None
led=L.MonthlyLedger(); t0=datetime(2026,11,1,tzinfo=Z)
for i in range(40): led.observe_spot_and_settle_savings(t0+timedelta(minutes=30*i),1.,dict(power=1.,baseline_kw=2.,stored_kw_th=0.,comfort_kw=0.,steady_cop=3.),.5,.5)
print("20 hours settled, row:",L.build_savings_row(led,"2026-11",t0+timedelta(hours=20)))
led=L.MonthlyLedger()
for i in range(100): led.observe_spot_and_settle_savings(t0+timedelta(minutes=30*i),1.,dict(power=1.,baseline_kw=2.,stored_kw_th=0.,comfort_kw=0.1,steady_cop=3.,wood_heated=True,fuel={"wood":[2.,None]}),.5,.5)
r=L.build_savings_row(led,"2026-11",t0+timedelta(days=40),wood_configured=True)
print("wood without a price:",{k:r.get(k,"absent") for k in ("savings_sek","cheaper_hours_sek","cooler_rooms_sek","less_energy_sek","saving_wood_cost")})
