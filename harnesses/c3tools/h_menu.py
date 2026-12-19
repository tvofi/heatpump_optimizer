"""Production finish_setup menu vs the options drawn in docs/img/setup/03-menu.png (transcribed: the PNG is a raster)."""
import asyncio,sys
sys.path.insert(0,"tests")
from harness import FakeHass
from heatpump_optimizer import config_flow as CF
DRAWN=["Quick setup (recommended)","Continue setup","Finish setup now"]
cls=next(v for k,v in vars(CF).items() if k.endswith("ConfigFlow") and isinstance(v,type))
f=cls(); f.hass=FakeHass(); f._data={}
r=asyncio.run(f.async_step_finish_setup(None))
mo=r["menu_options"]; labels=list(mo.values()) if isinstance(mo,dict) else mo
print("shown:",labels)
miss=[l for l in labels if l not in DRAWN]; print("not drawn:",miss); print("MISMATCH=%d"%len(miss))
