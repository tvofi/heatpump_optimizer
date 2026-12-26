"""Reviewer probes on the production coordinator (suite stand-in): snapshots, bounds, stores, repeated starts."""
import sys,os,asyncio,json,logging
sys.path[:0]=[os.getcwd()+"/tests",os.getcwd()+"/custom_components"]
logging.disable(logging.CRITICAL)
from harness import FakeHass,FakeEntry
from homeassistant.helpers import storage as D
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
B={"tibber_token":"x","weather_entity":"weather.home","dhw_temp_entity":"sensor.tank","dhw_tank_volume":300.0}
def boot(i,rate,**kw):
    c=Coord(FakeHass(),FakeEntry(entry_id=i,data={**B,**kw},options={} if rate is None else {"dhw_cooling_rate":rate})); asyncio.run(c._dhw_learner.async_load_profile()); return c
def used(c): return round(c._ctx._thermal_params.dhw_cooling_rate,3),c._dhw_learner.standby.samples
def learned(i,n,rate=.5,l=.3,**kw):
    c=boot(i,rate,**kw); c._dhw_learner.standby.apply(l); c._dhw_learner.standby.samples=n; asyncio.run(c._dhw_learner.async_save_profile()); return c
def strip(i,c,f):
    k=c._dhw_learner.profile_store._key; d=json.loads(D._DISK[k]); f(d.get("data",d)); D._DISK[k]=json.dumps(d)
def doc(c):
    d=json.loads(D._DISK[c._dhw_learner.profile_store._key]); return d.get("data",d)
c=learned("a",300); print("1 edit 0.9:",used(boot("a",.9)),"then again:",used(boot("a",.9)))
for v in (.05,3.0): learned(f"b{v}",50); print(f"2 edit to the form's edge {v}:",used(boot(f"b{v}",v)),"again",used(boot(f"b{v}",v)))
learned("c",300,rate=None); print("3 field unset, kept:",used(boot("c",None)),"default written explicitly:",used(boot("c",.5)), "default is",boot("zz",None)._ctx._thermal_params.dhw_cooling_rate)
s=learned("d",300)._dhw_learner.payload(); s.pop("cooling_configured",None); c=boot("d",.9); c._dhw_learner.apply_payload(s); print("4 snapshot of an earlier release restored after an edit:",used(c)); asyncio.run(c._dhw_learner.async_save_profile()); print("  next start:",used(boot("d",.9)))
c=learned("e",300); strip("e",c,lambda d:d.update(cooling_configured="x")); c=boot("e",.9); print("5 unreadable record, edit:",used(c),"stored now",doc(c).get("cooling_configured"),"next edit",used(boot("e",.7)))
c=learned("f",300); strip("f",c,lambda d:d.update(cooling_configured=99.0)); print("6 record out of range, unchanged:",used(boot("f",.5)))
c=learned("g",300,dhw_tank_volume=300.0); print("7 tank volume edited too:",used(boot("g",.5,dhw_tank_volume=180.0)))
c=learned("h",300); before=dict(doc(c)); boot("h",.5); print("8 unchanged start writes nothing:",before==doc(c))
c=learned("i",300); pat=[1.0]*6+[2.0]*6+[.5]*12; c._dhw_learner.hourly_profile=c._dhw_learner.normalize_profile(pat); asyncio.run(c._dhw_learner.async_save_profile()); h=doc(c)["hourly_profile"]; n=boot("i",.9); print("9 edit leaves the usage profile:",doc(n)["hourly_profile"]==h, "tank kept",doc(n)["tank_entity"])
