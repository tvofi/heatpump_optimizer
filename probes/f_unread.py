"""The frequency watchdog has stood down and its notice is up; one start cannot read the learning store; the next one can."""
import os, sys
root=sys.argv[1]; os.chdir(root); sys.path.insert(0,os.path.join(root,"tests/hastub")); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lvbase import *
from homeassistant.helpers import storage
from heatpump_optimizer import store as st
async def run(unread):
    storage._reset_store_disk(); REG.issues.clear(); dt_util.freeze(T0); hass=new_hass(); hass.bus.async_fire=lambda *a,**k: None
    hass.states.set("number.hz",FakeState("40",attributes={"unit_of_measurement":"Hz","min":20,"max":90,"step":1}))
    e=FakeEntry(data=house(compressor_freq_entity="number.hz",freq_control_mode="control"),entry_id="01H"); hass.config_entries.entries+=[e]
    nid="freq_watchdog_01H" if HEAD and hasattr(issues,"adopt") else "freq_watchdog"
    c=await setup(hass,e); await whole_cycle(c); c._freq_fallback=True; await c._learned.async_save()
    issues.set_issue(hass,"freq_watchdog",True,persistent=True,placeholders={"entity":"number.hz"},entry_id="01H")
    REG.restart(); log=[("trip",c._freq_fallback,nid in REG.shown())]
    real=storage.Store.async_load
    async def bad(self,*a,**k):
        if "thermal_learning" in str(getattr(self,"key",getattr(self,"_key",""))): raise OSError("disk busy")
        return await real(self,*a,**k)
    async def start(label,broken):
        for n in ("_HANDED","_STANDING","_WATCHES"): getattr(issues,n,{}).clear()
        st._UNREAD.clear()
        if broken: storage.Store.async_load=bad
        try: c=await reload(hass,e); await whole_cycle(c); await hass.settle()
        finally: storage.Store.async_load=real
        log.append((label,"stood down" if c._freq_fallback else "not known","notice" if nid in REG.shown() else "NO notice"))
    await start("start, store "+("unread" if unread else "read"),unread); dt_util.freeze(T0+timedelta(hours=1)); await start("next start",False)
    print("unread" if unread else "null",log)
async def main():
    for u in (False,True): await run(u)
asyncio.run(main())
