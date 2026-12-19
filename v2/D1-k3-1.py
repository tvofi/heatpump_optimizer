#!/usr/bin/env python3
"""V2 D1-k3-1: failed store read, then an ordinary save -> seeded document bytes replaced?

Metric (V2): per store key, does the on-disk JSON (stub _DISK) after
[seed; restart whose FIRST base-Store read raises HomeAssistantError(from OSError);
the loader; one ordinary save by the owning writer] still equal the seeded bytes?
  docs_clobbered = keys (of 4: legionella, dhw profile, dhw draws, room history)
  whose bytes differ AND whose seeded learned fields are gone.
Fault injected at homeassistant.helpers.storage.Store.async_load (the layer real HA
raises from), not at QuarantiningStore. Null arm: no fault.
Usage: PYTHONPATH=tests/hastub:custom_components python3 _v2/D1-k3-1.py
"""
import os, sys, asyncio, json, logging
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(k,"1")
sys.path.insert(0,"tests"); sys.path.insert(0,"custom_components")
logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta, timezone
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import storage as st
from homeassistant.util import dt as dtu
from harness import FakeHass
from heatpump_optimizer import store as hs, room_record, room_history
from heatpump_optimizer.legionella import LegionellaGuard, DisinfectionSwitch
from heatpump_optimizer.dhw_learning import DhwProfileLearner
from heatpump_optimizer.thermal_model import ThermalParameters
from heatpump_optimizer.rooms import RoomReading

P = ThermalParameters()
def legion(hass):
    return LegionellaGuard(hass, "v2e", lambda: P, {}, action=lambda: {},
        disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None), dhw_blocked=lambda: False)
def learner(hass):
    return DhwProfileLearner(hass, "v2e", lambda: P, publish=lambda **f: None,
        frozen=lambda *a, **k: None, heating_active=lambda: False, external_heat_active=lambda: False)
class E: entry_id = "v2e"
class C:
    def __init__(s, h): s.hass, s.entry = h, E()
T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)

async def rooms(coord, a, n):
    for i in range(a, a+n+1):
        now = T0 + timedelta(minutes=30*i+1); dtu.freeze(now)
        await room_record.async_note_cycle(coord, now, [RoomReading("sensor.r", 21.0)], room_record.House(-2.0, 30.0, 1.0, True))

async def arm(fault):
    st._reset_store_disk(); hs._NEWER_ON_DISK.clear(); room_record._RECORDS.clear()
    hass = FakeHass()
    dtu.freeze(T0 + timedelta(days=6))
    # seed
    g = legion(hass); g.last_cycle = T0; g.disinfect.owned = ["switch.x"]; await g.async_save()
    l = learner(hass); raw=[0.3]*24; raw[7]=3.0; l.hourly_profile = l.normalize_profile(raw)
    l.standby.rate, l.standby.samples = 0.9, 40; l.draw_stats.reservoirs["06:00-08:00"]=[4.0,5.0]
    await l.async_save_profile(); await l.async_save_draws()
    c = C(hass); await rooms(c, 0, 60); await room_record.async_flush(c)
    seeded = dict(st._DISK)
    room_record._RECORDS.clear()
    real = st.Store.async_load; failed=set()
    async def flaky(self):
        if fault and self._key not in failed:
            failed.add(self._key); e = OSError(5, "EIO")
            raise HomeAssistantError(f"Error reading {self._key}") from e
        return await real(self)
    st.Store.async_load = flaky
    try:
        dtu.freeze(T0 + timedelta(days=6, hours=1))
        g2 = legion(hass); await g2.async_load()          # loader may itself save
        l2 = learner(hass); await l2.async_load_profile(); await l2.async_load_draws()
        await l2.async_save_profile(); await l2.async_save_draws()
        c2 = C(hass); await rooms(c2, 200, 12)            # 12 closed rows -> _persist
    finally:
        st.Store.async_load = real; dtu.freeze(None)
    out = {}
    for k, v in seeded.items():
        now = st._DISK.get(k)
        d0, d1 = json.loads(v), json.loads(now) if now else None
        if k.endswith("legionella") or "legionella" in k:
            lost = d1 is None or d1.get("last_cycle") != d0.get("last_cycle") or d1.get("disinfection_owned") != d0.get("disinfection_owned")
        elif "room_history" in k:
            lost = len(room_history.loaded(d1).times) < len(room_history.loaded(d0).times)
        else:
            lost = d1 != d0 and json.dumps(d0, sort_keys=True) not in json.dumps(d1, sort_keys=True)
            # learned fields: compare the seeded values that matter
            if "profile" in k: lost = (d1 or {}).get("hourly_profile") != d0.get("hourly_profile") or (d1 or {}).get("standby_samples", (d1 or {}).get("cooling_samples")) != d0.get("standby_samples", d0.get("cooling_samples"))
        out[k] = (v != now, lost)
    return out

for name, f in (("fault", True), ("null", False)):
    r = asyncio.run(arm(f))
    for k, (chg, lost) in sorted(r.items()): print(f"# {name} {k}: bytes_changed={chg} learned_lost={lost}")
    print(f"RESULT v2_docs_clobbered_{name}={sum(1 for c,l in r.values() if c and l)} of {len(r)}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
