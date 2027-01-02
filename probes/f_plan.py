"""H1: whole cycles, every solve failing after the first plan; the clock set back b hours. Real minutes until the plan is called stale."""
import os, sys
root=sys.argv[1]; os.chdir(root); sys.path.insert(0,os.path.join(root,"tests/hastub")); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lvbase import *
from homeassistant.helpers import storage
async def run(b):
    storage._reset_store_disk(); REG.issues.clear(); dt_util.freeze(T0); hass=new_hass(); hass.bus.async_fire=lambda *a,**k: None
    e=FakeEntry(data=house(),entry_id="01H"); hass.config_entries.entries+=[e]; c=await setup(hass,e); await whole_cycle(c)
    def boom(*a,**k): raise RuntimeError("no solve")
    cm._run_in_process=boom; out=None
    for m in range(30,600,30):
        dt_util.freeze(T0+timedelta(minutes=m)-timedelta(hours=b))
        try: await whole_cycle(c)
        except Exception: pass
        if c._plan_is_stale(): out=m; break
    cm._run_in_process=inline; print(f"set back {b} h: plan called stale after {out} real minutes")
async def main():
    for b in (0,1,3,12): await run(b)
asyncio.run(main())
