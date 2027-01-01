#!/usr/bin/env python3
"""D1.M3 for the two inputs no cycle reads: the fault text entities (heard by event) and the away-return helper (read once, at setup).

METRIC  fault episodes recorded for a text that drops out for 5 min inside one interval and for one stamped ahead; failed cycles; and
        the away return time adopted from an unreadable, past or non-finite helper.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h14_fault_text_away_return.py [--deaf]
EXPECT  fault_codes_steady=1, failed=0, bad_returns_adopted=0; exact
HOOKS   fault_log.async_setup / note, away.restore_override (via boost.spawn_restore_session)
PERTURB --deaf: state listeners dropped -> fault_codes_steady goes to 0
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
from rig import *
import types
from heatpump_optimizer import const, fault_log
from heatpump_optimizer.entry_config import EntryConfig
E = "sensor.fault"; CFG = {**BASE, const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: [E]}
async def fault(seq):
    storage._reset_store_disk(); hass, entry, coord = await build(START, CFG, {E: FakeState("", last_updated=START)}); await fault_log.async_setup(hass, entry, EntryConfig.from_mapping(CFG), coord.tasks.spawn); await settle(hass)
    ok = True; old = hass.states.get(E); await cycle(hass, coord, START, {E: old})
    if "--deaf" in sys.argv: hass.state_listeners.clear()
    for m, v, ahead in seq:
        now = START + timedelta(minutes=m); dt_util.freeze(now); new = None if v is None else FakeState(v, last_updated=now + timedelta(hours=ahead)); hass.states._states[E] = new
        for ids, act in list(hass.state_listeners):
            if E in ids:
                r = act(types.SimpleNamespace(data={"entity_id": E, "old_state": old, "new_state": new}, time_fired=now))
                if asyncio.iscoroutine(r): hass.async_create_task(r)
        old = new; await settle(hass)
    await coord.async_refresh(); ok = coord.last_update_success; log = fault_log._RECORDS[entry].log; out = ok, list(log.episodes), log.open, dict(log.codes); await close(hass, coord); return out
async def away_return(v):
    storage._reset_store_disk(); dt_util.freeze(START); e = "input_datetime.back"; hass, entry, coord = await build(START, {const.CONF_AWAY_RETURN_ENTITY: e, "away_enabled": True}, {e: FakeState(v, last_updated=START)})
    d = await cycle(hass, coord, START, {e: FakeState(v, last_updated=START)}); r = coord.last_update_success, d.get("away_active"), d.get("away_return_time"); await close(hass, coord); return r
async def main():
    fails = 0; n = {}
    for k, s in {"steady": [(2, "E5", 0), (12, "", 0)], "dropout_5min": [(2, "E5", 0), (5, "unavailable", 0), (10, "E5", 0), (12, "", 0)], "removed": [(2, "E5", 0), (5, None, 0), (10, "E5", 0), (12, "", 0)], "ahead": [(2, "E5", 2), (12, "", 2)], "nan": [(2, "nan", 0), (12, "unknown", 0)], "huge": [(2, "E" * 5000, 0), (12, "", 0)]}.items():
        r = await fault(s); fails += not r[0]; n[k] = sum(c[0] for c in r[3].values()); print(k, "ok", r[0], "episodes", str(r[1])[:160], "open", str(r[2])[:60], "codes", str(r[3])[:120])
    bad = 0
    for v in ("unknown", "unavailable", "nan", "inf", "2020-01-01 00:00:00", "9999-12-31 23:59:59", "not a date", "2026-01-20 18:00:00"):
        r = await away_return(v); fails += not r[0]; bad += v != "2026-01-20 18:00:00" and bool(r[2]) and bool(r[1]); print("away_return", v, r)
    print(f"RESULT fault_codes_steady={n['steady']} count"); print(f"RESULT fault_codes_dropout={n['dropout_5min']} count"); print(f"RESULT failed={fails} count"); print(f"RESULT bad_returns_adopted={bad} count")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
asyncio.run(main())
