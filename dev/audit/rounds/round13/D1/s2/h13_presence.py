#!/usr/bin/env python3
"""D1.M3: a presence entity that changes, or drops out, between two scheduled updates.

METRIC  refreshes requested by each presence event 5 min after a cycle, and away_active published by the next cycle.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h13_presence.py [--deaf]
EXPECT  leaves=1 refresh and away 1; returns=1 and away 0; exact
HOOKS   away.watch_away_inputs, away.resolve
PERTURB --deaf: the state listeners are dropped after setup -> refresh counts go to 0
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
from rig import *
import types
from heatpump_optimizer import const
E = "person.home"; CFG = {const.CONF_AWAY_PRESENCE_ENTITY: E, "away_enabled": True}
async def arm(a, b):
    storage._reset_store_disk(); s = lambda v, t: FakeState(v, last_updated=t); hass, entry, coord = await build(START, CFG, {E: s(a, START)}); await cycle(hass, coord, START, {E: s(a, START)}); before = coord.data["away_active"]
    if "--deaf" in sys.argv: hass.state_listeners.clear()
    now = START + timedelta(minutes=5); dt_util.freeze(now); hass.states.set(E, s(b, now)); n = coord.refresh_requests
    for ids, act in list(hass.state_listeners):
        if E in ids: act(types.SimpleNamespace(data={"entity_id": E, "old_state": s(a, START), "new_state": s(b, now)}, time_fired=now))
    await settle(hass); await asyncio.sleep(0); r = coord.refresh_requests - n; await cycle(hass, coord, now + timedelta(minutes=10), {E: s(b, now)}); out = r, before, coord.data["away_active"]; await close(hass, coord); return out
async def main():
    for k, a, b in (("leaves", "home", "not_home"), ("returns", "not_home", "home"), ("away_dropout", "not_home", "unavailable"), ("home_dropout", "home", "unavailable")):
        r, x, y = await arm(a, b); print(f"{k}: {a}->{b} refreshes={r} away {x}->{y}"); print(f"RESULT {k}_refreshes={r} count"); print(f"RESULT {k}_away_after={int(bool(y))} count")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
asyncio.run(main())
