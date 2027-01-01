"""Every learned figure with a sample count, loaded from a store that counts 0: does it give way? 5 samples is the null. Run from the tree."""
import sys, asyncio
from pathlib import Path
t=Path.cwd(); sys.path[:0]=[str(t/p) for p in ("tests/hastub","tests","custom_components")]
from harness import FakeEntry, FakeHass
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer import thermal_learning as tl
class S:
    def __init__(s,d): s.data=dict(d)
    async def async_load(s): return dict(s.data)
    async def async_save(s,p): s.data=dict(p)
    async def async_wait_for_read(s): return None
CFG={"buffer_tank_volume":750.0,"two_zone_mode":"on","mixing_valve_mode":"manual","upper_floor_heat_loss":0.1,"lower_floor_heat_loss":0.08,"house_heat_loss_coefficient":0.18}
def load(extra):
    c=Coord(FakeHass(),FakeEntry(data=CFG,entry_id="r%d"%abs(hash(str(extra))))); base=c._learned.payload(); base.update(extra)
    c._learned.store=S(base); asyncio.run(c._learned.async_load()); return c
for key,count,val in (("buffer_cooling_rate","buffer_cooling_samples",2.0),("house_heat_loss_scale","house_heat_loss_samples",1.4),("lower_floor_loss_ratio","lower_floor_loss_samples",1.4),("cop_scale","cop_samples",0.8)):
    for n in (0,5):
        try:
            c=load({key:val,count:n}); p=c._learned.payload(); print(f"{key:24} samples {n}: stored {val} -> in use {p.get(key)}")
        except Exception as e: print(key,n,type(e).__name__,str(e)[:120])
