"""argv: root out.json. Fee vectors and booked ledgers of 5 fee modes x surplus x wood/hybrid x scenario, seeded."""
import sys, json, random, itertools, datetime as dt
root,out=sys.argv[1:]; sys.path[:0]=[root,root+"/tests/hastub",root+"/tests"]
from zoneinfo import ZoneInfo
import custom_components.heatpump_optimizer as pkg
from custom_components.heatpump_optimizer import grid_fee as G, ledger as L, scenario_savings as S
from custom_components.heatpump_optimizer.entry_config import EntryConfig as EC
UTC=dt.timezone.utc; TZ=ZoneInfo("Europe/Stockholm"); Q=dt.timedelta(minutes=15)
RULES="Nov-Mar Mon-Fri 06:00-22:00 = 0.25\nJul = 0.10\n22:10-05:50 = 0.07"
FEES={"none":(G.GridFeeSchedule(),None),"rules":(G.GridFeeSchedule(mode="rules",fixed=0.1,rules=G.parse_rules(RULES)),None),
 "fixed":(G.GridFeeSchedule(mode="rules",fixed=0.1),None),"entity":(G.GridFeeSchedule(mode="entity",fixed=0.1),0.4),"entity_unreadable":(G.GridFeeSchedule(mode="entity",fixed=0.1),None)}
def fee(s,v,a,b):
    if s.mode=="entity" and v is None: return None
    return s.settled_fee(a,b,s.current_fee(a,v),v) if hasattr(s,"settled_fee") else s.interval_fee(a,b,v)
res={"vec":{},"book":{}}
for name,(s,v) in FEES.items():
    res["vec"][name]=[x.hex() for off in (0,7) for m,d in ((1,12),(3,28),(7,4),(10,24))
        for x in s.fee_vector([(dt.datetime(2026,m,d,tzinfo=UTC)+dt.timedelta(minutes=off)+Q*i).astimezone(TZ) for i in range(192)],v).tolist()]
SNAP={"pump":{},"wood_idle":{"wood_heated":False},"wood":{"wood_heated":True,"fuel":{"wood":[3.0,0.5]}},"wood_unpriced":{"wood_heated":True,"fuel":{"wood":[None,None]}},
 "hybrid":{"hybrid_basis":True,"fuel":{L.HYBRID_SOURCE:[2.0,0.8]}},"hybrid_idle":{"hybrid_basis":True}}
cfg=EC.from_mapping({"scenario_savings_enabled":True,"scenario_source":"template","scenario_template":"flat","scenario_flat_price":1.1})
for (fn,(s,v)),pv,(sn,snap),gap in itertools.product(FEES.items(),(False,True),SNAP.items(),(False,True)):
    rng=random.Random(5); led=L.MonthlyLedger(); t=dt.datetime(2026,10,31,20,7,23,tzinfo=UTC)
    for i in range(60):
        el=rng.uniform(0.06,0.6); when=t.astimezone(TZ); rows=[]; a=when
        while a<t+dt.timedelta(hours=el):
            e=(a.astimezone(UTC).replace(minute=a.minute//15*15,second=0,microsecond=0)+Q).astimezone(TZ)
            spot=None if gap and i%9==4 and rows else rng.uniform(-0.2,3.0)
            rows.append((a,spot,fee(s,v,a,e),1.1,rng.uniform(0,3) if pv else None)); a=e
        p={"when":when,"price_steps":rows,"baseline_kw":rng.uniform(0,4),"power":rng.uniform(0,3),"stored_kw_th":rng.uniform(-1,1),"steady_cop":3.1,"comfort_kw":rng.uniform(0,.3),"pv_export_price":0.3,"space_reason":"x",**snap}
        kw=rng.uniform(0,4); kwh=kw*el; parts=L.interval_parts(p,el)
        for q in parts:
            f=q.hours/el if len(parts)>1 else 1.0
            pr={**p,"spot_price":q.spot,"grid_fee":q.fee,"scenario_price":q.scenario_price,"paid_pieces":q.priced(),"scenario_pieces":q.priced(scenario=True)}
            ok=led.observe_spot_and_settle_savings(q.when,float("nan") if q.spot is None else q.spot,pr,kwh*f,q.hours)
            S.maybe_book_interval(led,q.when,cfg,pr,kwh*f,q.hours,ok,clock=lambda t=t:t)
            L.book_metered(led,q,L.Metered(kwh,kwh*.2,.2,("",0.0),kw),f,p)
        t+=dt.timedelta(hours=el)
    now=dt.datetime(2026,12,5,tzinfo=UTC)
    rows=[led.savings_months(now,wood_configured=w,hybrid_configured=h) for w in (0,1) for h in (0,1)]
    res["book"]["|".join((fn,"pv" if pv else "-",sn,"gap" if gap else "-"))]={"months":led.months,"rows":rows}
json.dump(res,open(out,"w"),default=str)
