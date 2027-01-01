"""Load a store with a buffer rate at 0, 1 or 200 samples, with and without the volume anchor; what rate does the plan get (#5070)? Run from the tree."""
import sys, asyncio
from pathlib import Path
t=Path.cwd(); sys.path[:0]=[str(t/p) for p in ("tests/hastub","tests","custom_components")]
import inspect
from heatpump_optimizer import thermal_learning as tl
from heatpump_optimizer.thermal_model import ThermalParameters
from types import SimpleNamespace as NS
p=ThermalParameters.from_config({"buffer_tank_volume":750.0,"mixing_valve_mode":"manual"})
anchor=tl._buffer_volume_anchor(p)
from heatpump_optimizer.thermal_model import buffer_cooling_rate_bounds
from heatpump_optimizer.thermal_learning import default_buffer_cooling_rate
default=default_buffer_cooling_rate(750.0)
class L:
    def __init__(s): s.reset=None; s._ports=NS(params=lambda:p,config=lambda:{"buffer_tank_volume":750.0}); s._params=p
    def reset_buffer(s,r,*a): s.reset=r
for samples in (0,1,200):
    for anchored in (False,True):
        st={"buffer_cooling_rate":8*default,"buffer_cooling_samples":samples}
        if anchored: st[tl.BUFFER_VOLUME_ANCHOR_KEY]=anchor
        l=L(); key=tl._buffer_load_key(l,st,p)
        print(f"samples={samples:3} anchor={anchored!s:5} -> {'KEPT stored 8x default' if key else 'default'}")
