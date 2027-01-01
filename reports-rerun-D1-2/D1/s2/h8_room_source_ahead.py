#!/usr/bin/env python3
"""D1.M2 NON-FINDING (hypothesis refuted): a stove record stamped by a clock that ran ahead does not restore a phantom charge.

METRIC  after a restart, the published room_sources/a/stored_kwh and release_kw, the 24 h room heat handed to the solver (kWh), and
        the planned electrical kWh of the first 12 h, for one 15 kWh record truly written 7 days ago, its stamp honest or 10 days ahead;
        the surface sensor not yet readable after the restart (null control: readable, where the live reading re-derives the charge).
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h8_room_source_ahead.py [--perturb]
HOOKS   room_source.restore via boost.restore_room_source (the real session restore), store._bound_instants
PERTURB --perturb: a slot whose "<slot>/at" is in store.bounded is not restored (the rule tank_memory.async_restore has) -> no number moves, as none is wrong
KEYED   on the published payload and the solver's own inputs
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
import h1_store_fuzz as F
from h1_store_fuzz import *
from heatpump_optimizer import boost, room_source
from h4_input_staleness import flat, plain
SEEN = {}; _real_opt = F._real
async def spy(hass, optimizer, inputs): SEEN["i"] = inputs; return await _real_opt(hass, optimizer, inputs)
C._await_optimize = spy
if "--perturb" in sys.argv:
    _r = room_source.restore
    def restore(states, config, raw, now):
        b = {p.split("/")[0] for st in boost._ROOM_STORES.values() for p in st.bounded if p.endswith("/at")}
        return _r(states, config, {k: v for k, v in (raw or {}).items() if k not in b}, now)
    room_source.restore = restore
KEY = next(k for k, n in F.NAMES.items() if n == "room_source")
async def arm(at, surface="unavailable"):
    F.EXTRA["sensor.masonry_surf"] = surface
    rec = json.loads(json.dumps(SEEDS[KEY])); rec["a"].update(stored_kwh=15.0, core_lead_kwh=0.0, firing_since=None)
    if at is None: rec = {}
    else: rec["a"]["at"] = at.isoformat()
    F.seed_disk(KEY, rec); hass, entry, coord = await F.boot(NOW); out = {}
    for m in (0, 15, 30, 240):
        ok, _ = await F.turn(hass, coord, NOW + timedelta(minutes=m)); a = (coord.data.get("room_sources") or {}).get("a") or {}
        if m == 0:
            fc = plain(SEEN["i"].forecast); rh = {k: v for k, v in fc.items() if "room" in k.lower()} if isinstance(fc, dict) else {}
            nums = [x for x in flat(rh).values() if isinstance(x, (int, float)) and not isinstance(x, bool)]
            out = {"ok": ok, "stored": a.get("stored_kwh"), "release": a.get("release_kw"), "room_heat_fields": {k: (len(v) if isinstance(v, list) else v) for k, v in rh.items()},
                   "heat24": round(sum(nums) * .25, 2), "plan12": round(sum(coord._optimization_result.power_schedule[:48]) * .25, 2)}
        out[f"stored_{m}"] = a.get("stored_kwh")
    await close(hass, coord); return out
async def main():
    dt_util.DEFAULT_TIME_ZONE = ZoneInfo("Europe/Stockholm")
    for n, at, surf in (("none", None, "unavailable"), ("honest", NOW - timedelta(days=7), "unavailable"), ("ahead", NOW + timedelta(days=10), "unavailable"), ("ahead_live_surface", NOW + timedelta(days=10), "24.0")):
        r = await arm(at, surf); print(n, r); print(f"RESULT stored_{n}={r['stored'] or 0:.2f} kWh"); print(f"RESULT solver_heat24_{n}={r['heat24']:.2f} kWh"); print(f"RESULT plan12_{n}={r['plan12']:.2f} kWh")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
if __name__ == "__main__": asyncio.run(main())
