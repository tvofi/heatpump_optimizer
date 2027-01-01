"""Reviewer's own: what an updating home's stored record gives, through the coordinator's own load, save and solve."""
import asyncio, logging, sys
sys.path[:0]=["tests","custom_components","tests/hastub"]; logging.disable(50)
from harness import FakeEntry, FakeHass, FakeState
import profiles
from heatpump_optimizer.comfort_learning import ComfortLearner
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
REC=lambda c,l=None,**k:{"configured_weight":c,"learned_weight":l or c,"evidence":0.0,"overrides":0,"history":[],**k}
async def no(*a,**k): return None
def start(stored,weight,learn=False,feed="EUR/kWh",inst="EUR",state="0.2"):
    h=FakeHass(); h.config.currency=inst
    h.states.set("sensor.feed",FakeState(state,unit=feed))
    e=FakeEntry(data={**profiles.house(),"weather_entity":"weather.home","comfort_weight":weight,"comfort_learning_enabled":learn,"price_source":"entity","price_entity":"sensor.feed"})
    w=[]; h.config_entries.async_update_entry=lambda en,**k:w.append(k["options"]["comfort_weight"])
    c=HeatPumpOptimizerCoordinator(h,e); saved=[]
    async def load(): 
        if isinstance(stored,Exception): raise stored
        return stored
    async def save(d): saved.append(d["comfort"])
    c._accuracy_store.async_load=load; c._accuracy_store.async_wait_for_read=no; c._accuracy_store.async_save_if_changed=save
    asyncio.run(c._async_load_accuracy()); return c,w,saved
def eff(c):
    f=c._solve_hubs(96,banded=True)[0]; return round(f.comfort_weight*f.money_level,3), round(f.comfort_weight,2)
def show(t,*a,prices=True,**k):
    c,w,s=start(*a,**k); first=eff(c); c._prices=[{"total":.2}] if prices else []
    asyncio.run(c._async_save_accuracy()); print(f"{t:52s} first solve {first} after save {eff(c)} entry {w} stored {s[-1]['configured_weight'] if s else None}",flush=True); return c,w,s
OLD={"comfort":REC(.5)}
show("old record 0.5",OLD,.5)
show("no store file, entry 0.5",None,.5)
show("store read raises, entry 0.5",OSError("x"),.5)
show("store without a comfort record, entry 0.5",{"mode":"auto"},.5)
show("weight changed 5 -> 0.5 since the last save",{"comfort":REC(5.)},.5)
show("old record 0.5, sensors differ",{**OLD,"learner_entities":{"indoor_temp_entity":"sensor.old"}},.5)
show("learning on, learned 1.0 of 5",{"comfort":REC(5.,1.)},5.,learn=True)
show("learning on, learned 12 of 5",{"comfort":REC(5.,12.)},5.,learn=True)
show("learning on, configured 0.5, no store",None,.5,learn=True)
show("feed unavailable, SEK instance, prices held",OLD,.5,feed=None,inst="SEK",state="unavailable")
c,w,s=show("crash: store saved, entry write lost (1st run)",OLD,.5)
show("crash: next start on that store, entry still 0.5",{"comfort":s[-1]},.5)
show("after the reload, entry 5.0",{"comfort":s[-1]},5.)
