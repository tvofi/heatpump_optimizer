"""V2 for D1-k2-2. Real boost.restore + BoostState.expire through the stub disk.
Metric: hourly restarts at NOW+k h (k=0..60); each boot = fresh coord, restore(),
then the running instance's own expiry (held.expire at boot+2h+1min, as overlay
does each cycle) before the next restart. Count boots where dhw boost is active
right after restore, and the stored dhw/until at the end. Arms: writer clock
48 h ahead (until=NOW+50h) vs honest (until=NOW+2h)."""
import asyncio, json, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
import homeassistant.util.dt as dt_mod
from homeassistant.helpers import storage as storage_stub
from harness import FakeEntry, FakeHass
from heatpump_optimizer import boost, const
NOW = datetime(2026, 1, 12, 12, 0, tzinfo=timezone.utc); H = timedelta(hours=1)
class Coord:
    def __init__(self, eid):
        self.hass = FakeHass(); self.data = {"dhw_enabled": True}; self.entry = FakeEntry(entry_id=eid)
    def arbiter_inputs(self): return None
    def adopt_action(self, a): pass
def arm(until):
    storage_stub._reset_store_disk()
    key = f"{const.DOMAIN}_e_boost"
    storage_stub._DISK[key] = json.dumps({"dhw": {"until": until.isoformat()}})
    active = []; held_h = 0
    for k in range(0, 61):
        t = NOW + k * H
        dt_mod.freeze(t)
        c = Coord("e")
        asyncio.run(boost.restore(c))
        held = boost.held_for(c)
        if held.active("dhw", t): active.append(k)
        held.expire(t + 2 * H + timedelta(minutes=1))   # running instance sees its expiry
        dt_mod.freeze(None)
    raw = storage_stub._DISK.get(key)
    return active, raw
for label, until in (("ahead48", NOW + 50 * H), ("honest", NOW + 2 * H)):
    a, raw = arm(until)
    print(f"RESULT v2_{label}_boots_active={len(a)} of 61 first={a[:3]} last={a[-1:]}  disk={raw}")
