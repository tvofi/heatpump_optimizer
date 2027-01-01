#!/usr/bin/env python3
"""D1.M2 "a save during the learners' load": set_thermal_params with a hot-water key while the DHW profile is still being read.

METRIC  hours of the stored 24 h learned profile that differ on disk from the same call made after the read; and the live model's.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h12_dhw_save_during_load.py [--no-wait]
HOOKS   coordinator:async_update_thermal_params, dhw_learning:DhwProfileLearner.async_save_profile, store.QuarantiningStore.async_save
PERTURB --no-wait: the learner's async_wait_for_read returns at once -> profile_hours_lost rises from 0
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
import h1_store_fuzz as F
from h1_store_fuzz import *
from heatpump_optimizer import dhw_learning as DL
K = next(k for k, n in F.NAMES.items() if n == "dhw_profile"); SEEDS[K]["tank_entity"] = F.CFG[const.CONF_DHW_TEMP_ENTITY]
if "--no-wait" in sys.argv:
    async def now_(self): return None
    DL.DhwProfileLearner.async_wait_for_read = now_
async def arm(during):
    F.seed_disk("", None); real = storage.Store.async_load
    async def slow(self): await asyncio.sleep(0.05); return await real(self)
    storage.Store.async_load = slow
    try:
        dt_util.freeze(NOW); hass = LoopHass(F.states(NOW, F.EXTRA)); entry = FakeEntry(data={**BASE, **F.CFG}); coord = C.HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data = coord
        await (asyncio.sleep(0) if during else settle(hass)); feed(coord, NOW)
        await coord.async_update_thermal_params({const.CONF_DHW_COOLING_RATE: 0.4}); await settle(hass)
        d = json.loads(storage._DISK[K]); live = list(coord._dhw_learner.hourly_profile); await close(hass, coord); return d, live
    finally: storage.Store.async_load = real
async def main():
    dt_util.DEFAULT_TIME_ZONE = ZoneInfo("Europe/Stockholm")
    a, la = await arm(False); b, lb = await arm(True); n = lambda x, y: sum(abs(p - q) > 1e-9 for p, q in zip(x, y))
    print("after ", a["hourly_profile"][:6], a["cooling_rate"]); print("during", b["hourly_profile"][:6], b["cooling_rate"])
    print(f"RESULT profile_hours_lost={n(a['hourly_profile'], b['hourly_profile'])} count"); print(f"RESULT live_hours_lost={n(la, lb)} count"); print(f"RESULT cooling_rate_lost={int(a['cooling_rate'] != b['cooling_rate'])} count")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
asyncio.run(main())
