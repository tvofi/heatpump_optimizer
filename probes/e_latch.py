"""All three latch notices over one start that cannot read either store, through the real cycle; and the stand-down notice with the feature taken off meanwhile."""
import os, sys
root=sys.argv[1]; os.chdir(root); sys.path.insert(0,os.path.join(root,"tests/hastub")); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lvbase import *
from homeassistant.helpers import storage
from heatpump_optimizer import store as st
IDS=("freq_watchdog","cop_degradation","accuracy_drift")
async def run(unread,off):
    storage._reset_store_disk(); REG.issues.clear(); dt_util.freeze(T0); hass=new_hass(); hass.bus.async_fire=lambda *a,**k: None
    hass.states.set("number.hz",FakeState("40",attributes={"unit_of_measurement":"Hz","min":20,"max":90,"step":1}))
    hass.states.set("sensor.p",FakeState("1.5",attributes={"unit_of_measurement":"kW"})); hass.states.set("sensor.q",FakeState("5",attributes={"unit_of_measurement":"kW"}))
    e=FakeEntry(data=house(compressor_freq_entity="number.hz",freq_control_mode="control",heat_pump_power_entity="sensor.p",heat_pump_thermal_power_entity="sensor.q"),entry_id="01H"); hass.config_entries.entries+=[e]
    c=await setup(hass,e); await whole_cycle(c)
    for i in IDS: issues.set_issue(hass,i,True,persistent=True,placeholders={"entity":"number.hz"},entry_id="01H")
    REG.restart(); real=storage.Store.async_load
    keys=(c._learned.store._store_key,c._snapshot_store._store_key)
    async def bad(self,*a,**k):
        if str(getattr(self,"key",getattr(self,"_key",""))) in keys: raise OSError("disk busy")
        return await real(self,*a,**k)
    log=[]
    async def start(label,broken):
        for n in ("_HANDED","_STANDING","_WATCHES"): getattr(issues,n,{}).clear()
        st._UNREAD.clear()
        if broken: storage.Store.async_load=bad
        try: c=await reload(hass,e); await whole_cycle(c); await hass.settle()
        finally: storage.Store.async_load=real
        log.append((label,[i for i in IDS if f"{i}_01H" in REG.shown()]))
    if off: e.data={**e.data,"freq_control_mode":"observe"}
    await start("first start",unread); dt_util.freeze(T0+timedelta(hours=1)); await start("next start, store read, no latch stored",False)
    print("unread" if unread else "read","frequency control off" if off else "",log)
async def main():
    for u in (False,True):
        for o in (False,True): await run(u,o)
asyncio.run(main())
