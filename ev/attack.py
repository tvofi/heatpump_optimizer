"""Reviewer's own probe (builder: the fix reviewer, not the finder). Run from a tree root."""
import sys, math; sys.path.insert(0,"tests")
from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as c, coordinator as co, fault_hold, freq_control, quiet_windows
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.inputs import InputReader
N=datetime.now(timezone.utc)
def st(v,mins=1,poll=False,unit=None,attrs=None):
    t=N-timedelta(minutes=mins)
    kw=dict(last_updated=t-timedelta(minutes=5) if poll else t,last_reported=t,attributes=attrs or {})
    if unit: kw["unit"]=unit
    return FakeState(v,**kw)
def show(n,f):
    try: print(n, f())
    except Exception as e: print(n,"RAISE",type(e).__name__,e)
def inlet(*a,**k): return lambda: co._dhw_inlet_c(FakeHass({"s.i":st(*a,**k)}),"s.i")
show("inlet 50F",inlet("50",unit="°F")); show("inlet 200F",inlet("200",unit="°F")); show("inlet 283K",inlet("283.15",unit="K"))
show("inlet quiet 3d",inlet("8",4320)); show("inlet polled 25h",inlet("8",1500,True)); show("inlet future",inlet("8",-60)); show("inlet nan",inlet("nan"))
show("inlet W unit",inlet("8",unit="W"))
def fee(v,unit=None,mins=1,poll=False,extra=None):
    cfg={"grid_fee_mode":"entity","grid_fee_entity":"s.f",**(extra or {})}
    return lambda: co._grid_fee_entity_value(FakeHass({"s.f":st(v,mins,poll,unit)}),cfg)
for a in [("0.4","SEK/kWh"),("40","öre/kWh"),("400","SEK/MWh"),("0.4",None),("0","SEK/kWh"),("-0.1","SEK/kWh"),("unavailable",None),("inf",None),("abc",None),("0.4","kWh"),("0.4","MWh")]: show(f"fee {a}",fee(*a))
show("fee quiet 40d",fee("0.4",None,57600)); show("fee polled 27h",fee("0.4",None,1620,True)); show("fee polled 27h wd off",fee("0.4",None,1620,True,{"staleness_watchdog_enabled":False}))
show("fee future",fee("0.4",None,-30))
rng={"min":20,"max":90}
def fr(n,s,**d): 
    h=FakeHass(d); return lambda: freq_control.resolve_reading(n,s,h.states.get,30.0,120.0)
show("freq number",fr("n.f",None,**{"n.f":st("45",attrs=rng)})); show("freq both",fr("n.f","s.f",**{"n.f":st("45",attrs=rng),"s.f":st("50",unit="Hz")}))
show("freq number+sensor dead",fr("n.f","s.f",**{"n.f":st("45",attrs=rng),"s.f":st("50",45,True)})); show("freq sensor missing",fr("n.f","s.f",**{"n.f":st("45",attrs=rng)}))
show("freq rpm->kHz",fr(None,"s.f",**{"s.f":st("50",unit="kHz")})); show("freq quiet",fr(None,"s.f",**{"s.f":st("0",900)}))
P=c.CONF_POWER_ENTITY
for v,m,p,u in [("1.2",2,False,"kW"),("1200",2,False,"W"),("1.2",180,True,"kW"),("0",2,False,"kW"),("1.2",180,False,"kW")]:
    h=FakeHass({"s.p":st(v,m,p,u)}); show(f"meter {v}{u} {m} poll={p}",lambda: quiet_windows.measured_ceiling_kw({P:"s.p"},h.states.get,5.0))
show("meter config id list",lambda: quiet_windows.measured_ceiling_kw({P:["x"]},FakeHass({}).states.get,5.0))
# future-stamped flags on the UNBOUNDED readers
F=c.CONF_HEAT_PUMP_FAULT_ENTITY
for lab,m in (("past",5),("future",-60)):
    h=FakeHass({"b.f":st("on",m)}); r=InputReader(h,{F:"b.f"}).read_bool(F,max_age_minutes=__import__("heatpump_optimizer.inputs",fromlist=["x"]).UNBOUNDED); print("fault flag",lab,r.flag,r.ok,r.problem)
