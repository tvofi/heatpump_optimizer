"""The collector's stored rows, loaded through its store: every stamp spelling the load admits."""
import harness, asyncio, json
from datetime import datetime, timezone
from harness import FakeHass
from homeassistant.helpers import storage
from heatpump_optimizer import debugger
from heatpump_optimizer.const import DOMAIN
T="2026-01-15T06:00:00+00:00"
async def go(stamp, field="rows"):
    storage._DISK.clear(); storage._VERSIONS.clear(); k=f"{DOMAIN}_dbg_debug"
    row={"rows":{"t":stamp,"mode":"auto"},"snapshots":{"t":stamp,"cycle":1,"data":"{}"},"lifecycle":{"t":stamp,"event":"load"}}[field]
    storage._DISK[k]=json.dumps({"started_at":T,"final":False,"rows":[],"snapshots":[],field:[row]}); storage._VERSIONS[k]=1
    c=debugger.DebugCollector(FakeHass(),"dbg",lambda co:co.close()); await c.async_load()
    return getattr(c,field)
for s in (T,"2026-01-15T06:00:00","2026-01-15 06:00","junk","",None,5,"2026-W03-4T06:00:00","2026-01-15T06:00:00+23:59"," 2026-01-15T06:00","0001-01-01T00:00:00+05:00","0001-01-01T00:00:00"):
    for field in ("rows","snapshots","lifecycle"):
        try: print(repr(s),field,asyncio.run(go(s,field)))
        except Exception as e: print(repr(s),field,type(e).__name__,e)
