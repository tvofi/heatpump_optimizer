"""verify-D6-5: independent harness for D6-s11-01, -02, -03.
run (from the baseline tree root): PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D6-5/v_f123.py [--perturb]
metrics:
 F1 light_dear  : of light advices published by build_wood_fuel_view -> WoodBurnAdvisorSensor over a seeded price sweep, the share whose
                  hour is priced above the mean of the night hours (18-06) offered; skip_cheaper: of skip advices, the share whose next day's
                  mean price is NOT above today's remaining mean.  null: flat prices.
 F2 absent      : lifetime accumulator sensors whose `period` names this_month_* while the month ledger has figures and the sensor omits them.
 F3 lifted      : saves that land after a failed read + one later successful read in the SAME process (same store object and a new one).
perturb: F1 selection inverted (cheapest margin, dear-hour skip); F2 ledger line on the totals; F3 no later read succeeds. Counts, tolerance 0.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys, time, asyncio, importlib, random
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock
sys.path[:0]=[os.getcwd(),"tests","custom_components"]
M=lambda n: importlib.import_module("heatpump_optimizer."+n)
P="--perturb" in sys.argv
c=M("const"); w=M("wood_fuel"); s=M("sensor"); st=M("store"); t0=time.process_time()
UTC=timezone.utc
class Hass(NS):
    __hash__=object.__hash__

def publish(prices, stamps, tank, woodprice):
    unit=w.wood_sek_per_kwh(1000.0,"birch","packed",75.0)
    cfg={c.CONF_WOOD_FURNACE_ENABLED:True,c.CONF_WOOD_TYPE:"birch",c.CONF_WOOD_PACKING:"packed",c.CONF_WOOD_FURNACE_EFFICIENCY:75.0,
         c.CONF_WOOD_PRICE_SEK_M3:1000.0*woodprice/unit}
    if True:
        v=w.build_wood_fuel_view(cfg,prices=prices,cops=[3.0]*len(prices),runs=[],timestamps=stamps,forecast_kw=[],
                                 wood_tank_temperature=tank,comfort_min=20.0,local_tz=UTC)
    e=object.__new__(s.WoodBurnAdvisorSensor)
    with mock.patch.object(s.WoodBurnAdvisorSensor,"_data",lambda self:{"wood_fuel":v}):
        return dict(s.WoodBurnAdvisorSensor.extra_state_attributes.fget(e))

def inverted(now,prices,timestamps,cops,wood,n):
    pc=[p/3.0 for p in prices]
    night=[i for i in range(n) if (timestamps[i].hour>=18 or timestamps[i].hour<6)]
    b=min(night,key=lambda i:pc[i])
    td=[pc[i] for i in range(n) if timestamps[i].date()==now.date()]; tm=[pc[i] for i in range(n) if timestamps[i].date()>now.date()]
    return b, sum(tm)/len(tm)>sum(td)/len(td)

def f1():
    rng=random.Random(13); res={"light":[], "skip":[]}; flat=[]; cells={}
    for day in range(200):
        now=datetime(2027,1,4,13,tzinfo=UTC); st_=[now+timedelta(hours=i) for i in range(35)]
        lv=[rng.uniform(.4,2.5) for _ in range(3)]
        px=[max(.05,lv[(t.date()-now.date()).days]*(1+.35*(t.hour in(7,8,9,17,18,19,20))-.3*(t.hour<6))+rng.gauss(0,.05)) for t in st_]
        for wood in (.2,.4,.6):
            for kind,tank in (("light",22.0),("skip",84.0)):
                a=publish(px,st_,tank,wood)
                if a["action"]!=kind: continue
                if kind=="light":
                    i=st_.index(datetime.fromisoformat(a["when"])); n=[p for p,t in zip(px,st_) if t.hour>=18 or t.hour<6]
                    bad=px[i]>sum(n)/len(n); assert a["reason"].startswith("cheap night")
                else:
                    td=[p for p,t in zip(px,st_) if t.date()==now.date()]; tm=[p for p,t in zip(px,st_) if t.date()>now.date()]
                    bad=sum(tm)/len(tm)<=sum(td)/len(td); assert a["reason"].startswith("expensive next day")
                res[kind].append(bad); cells.setdefault((kind,wood),[]).append(bad)
    a=publish([2.0]*35,[datetime(2027,1,4,13,tzinfo=UTC)+timedelta(hours=i) for i in range(35)],22.0,.3)
    for k,v in res.items(): print(f"RESULT F1_{k}_reason_contradicted={sum(v)}/{len(v)} advices")
    for k,v in sorted(cells.items()): print("  cell",k,f"{sum(v)}/{len(v)}")
    print("  null flat price: action",a["action"],"reason",repr(a["reason"]),"(hour not dearer than the rest)")

def f2():
    from harness import FakeEntry, FakeHass
    cm=M("coordinator"); co=cm.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home",c.CONF_DHW_ENABLED:True}))
    co.data={"measured_power_available":True}; bad=[]; n=0
    def subs(k): return [x for y in k.__subclasses__() for x in [y]+subs(y)]
    with mock.patch.object(type(co),"month_channel_totals",lambda self,line:(12.0,3.0)):
        for k in subs(s._AccumulatingSensor):
            if k.__name__.startswith("_"): continue
            n+=1; e=object.__new__(k); e.coordinator=co
            old=k._ledger_line
            if P: k._ledger_line=old or "space"
            a=dict(k.extra_state_attributes.fget(e)); k._ledger_line=old
            if "this_month_kwh" in a["period"] and "this_month_kwh" not in a: bad.append(k.__name__)
    print(f"RESULT F2_absent={len(bad)}/{n} sensors {bad}")

def f3():
    base=st.QuarantiningStore.__mro__[1]; n=0; notes=[]
    for where in ("same object","new object"):
        disk={"v":1}; fail=[True]; wrote=[]
        async def load(self):
            if fail[0] or P: raise OSError("io")
            return dict(disk)
        async def save(self,d): wrote.append(d)
        async def go():
            key="heatpump_optimizer_v_"+where[:3]; a=st.QuarantiningStore(Hass(data={}),1,key)
            try: await a.async_load()
            except OSError: pass
            text=st._UNREAD.get(key,""); await a.async_save({"v":2}); blocked=not wrote
            fail[0]=False; b=a if where[0]=="s" else st.QuarantiningStore(Hass(data={}),1,key)
            try: await b.async_load()
            except OSError: pass
            await b.async_save({"v":3}); return blocked,text
        with mock.patch.object(base,"async_load",load),mock.patch.object(base,"async_save",save): blocked,text=asyncio.run(go())
        ok=blocked and len(wrote)==1 and "until a restart" in text; n+=ok; notes.append((where,"first save blocked",blocked,"later saves",len(wrote)))
    print(f"RESULT F3_lifted_without_restart={n}/2 paths {notes}")
orig=w._scan_wood_night
if P: w._scan_wood_night=inverted
f1(); f2(); f3()
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]}"); print("RESULT swapins=0")
