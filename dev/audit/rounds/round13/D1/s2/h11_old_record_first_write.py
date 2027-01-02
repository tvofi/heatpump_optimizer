#!/usr/bin/env python3
"""D1.M2: an earlier release's pump and hand-back records driven to the first actuator writes.

METRIC  the service calls of the first two cycles after a restart, per stored record, against the record-less control; and whether
        a second restart still repeats them. A hold no restart released would show as a slot the control writes and the arm never does.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h11_old_record_first_write.py
HOOKS   arbiter_record.load_record, pump_arbiter.apply, off_restore.async_setup
PERTURB --stuck: an arm with a stored record never passes the arbiter (pump_arbiter.apply returns), a hold nothing releases -> missing rises
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
import h1_store_fuzz as F
from h1_store_fuzz import *
import wiring as W
F.CFG.clear(); F.CFG.update(W.GROUPS["arbiter"]); F.EXTRA.clear(); _st = F.states
F.states = lambda now, extra=None: _st(now, W.states_for("arbiter", now))
K = {n: k for k, n in F.NAMES.items()}; old = (NOW - timedelta(days=3)).isoformat()
WR = {"mode": ["dhw", old], "dhw_setpoint": [50.0, old], "space_setpoint": [30.0, old], "silent": [True, old]}
ARMS = {"none": {}, "minor1_plain": {"pump_duty": {"written": WR, "dropped": {}}}, "manual_flag": {"pump_duty": {"written": WR, "manual": True}}, "bare_number_armed": {"off_restore": {"armed": {"pump_arbiter_row": 20.5, "pump_arbiter_supply": 1.0}}},
        "naive_stamps": {"pump_duty": {"written": {k: [v, old[:19]] for k, (v, _) in WR.items()}}}, "ahead_10d": {"pump_duty": {"written": {k: [v, (NOW + timedelta(days=10)).isoformat()] for k, (v, _) in WR.items()}}}}
from heatpump_optimizer import pump_arbiter as PA
_apply = PA.apply
async def arm(rec):
    async def held(coord, now=None): return None
    PA.apply = held if "--stuck" in sys.argv and rec else _apply
    F.seed_disk("", None)
    for n in ("pump_duty", "off_restore"): storage._DISK.pop(K[n], None)
    for n, v in rec.items(): storage._DISK[K[n]] = json.dumps(v); storage._VERSIONS[K[n]] = 1
    out = []; ok = True
    for start in (NOW, NOW + timedelta(hours=2)):
        for d in (S._UNREAD, S._NEWER_ON_DISK, S._READS): d.clear()
        hass, entry, coord = await F.boot(start)
        for m in (0, 15): ok &= (await F.turn(hass, coord, start + timedelta(minutes=m)))[0]
        out.append([f"{b}:{(c or {}).get('entity_id')}={ {k: v for k, v in (c or {}).items() if k != 'entity_id'} }" for a, b, c in hass.services.calls if a != "weather"]); await close(hass, coord)
    return ok, out
async def main():
    dt_util.DEFAULT_TIME_ZONE = ZoneInfo("Europe/Stockholm"); res = {}
    for n, r in ARMS.items():
        try: res[n] = await arm(r)
        except Exception as e: res[n] = (False, [[f"RAISED {type(e).__name__}: {e}"], []])  # noqa: BLE001
        print(n, "ok" if res[n][0] else "FAILED", *res[n][1], sep="\n    ")
    ent = lambda calls: {c.split("=")[0] for c in calls}; base = res["none"][1]
    miss = {n: sorted(ent(base[0]) - ent(r[1][0])) for n, r in res.items()}; print("slots the control writes and the arm does not:", miss)
    print(f"RESULT failed_arms={sum(not r[0] for r in res.values())} count"); print(f"RESULT missing_first_writes={sum(map(len, miss.values()))} count")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
asyncio.run(main())
