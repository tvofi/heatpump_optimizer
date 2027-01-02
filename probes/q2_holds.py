"""Holds x ends, written commands in order; an unwritable store; removal and new set-up. Prints one line a cell."""
import sys, os
sys.argv = [sys.argv[0]]
import q1_ends as Q
from q1_ends import *
CONF = {**HOUSES["control"], "dhw_disinfection_switch_entity": "switch.disinf", "dhw_disinfection_switch_mode": "control", "room_temperature_entities": ["sensor.r1", "sensor.r2"], "debug_collect_enabled": True, "heat_pump_fault_text_entities": ["sensor.fault"]}
HANG = float(os.environ.get("HANG", "4"))
def cmds(h, n): return [(w[2], w[3].get("entity_id", "").split(".")[-1], w[3].get("value", w[3].get("option"))) for w in h.writes[n:]]
async def cell(hold, end, bad=None):
    storage._reset_store_disk(); SOLVE_S[0] = 0.0
    dt_util.freeze(T0); h, e = House(st()), Entry(data=dict(CONF))
    await H.ha_setup_entry(integration, h, e); await settle(h); c = e.runtime_data
    for m in (30, 60): await tick(h, c, m); await settle(h)
    g = c._legionella
    if hold == "disinfection":
        g._open(dt_util.now(), dt_util.now(), shown=True) if "shown" in __import__("inspect").signature(g._open).parameters else g._open(dt_util.now(), dt_util.now()); g.cycle.shown = True; c._pipeline.hub.action = {**c._current_action, "dhw_reason": "legionella", "dhw_power": 2.0}; await g._drive_switch(True); await g.async_save()
    if hold == "frost": C.pump_arbiter.state_for(c).frost_holding = True
    if hold in ("off", "boost"): await c.async_set_mode(hold); await settle(h)
    dt_util.freeze(T0 + timedelta(minutes=72)); st(h); n = len(h.writes); before = dict(DISK)
    real = storage.Store.async_save
    if bad:
        async def fail(self, data):
            if bad == "hang": await asyncio.sleep(HANG)
            raise OSError(28, "No space left on device")
        storage.Store.async_save = fail
    t = time.monotonic()
    if end == "stop": await H.ha_stop_event(h)
    else: await H.ha_unload_entry(integration, h, e)
    took = round(time.monotonic() - t, 1); storage.Store.async_save = real
    out = cmds(h, n); kept = bad and sum(before[k] == DISK.get(k) for k in before)
    if end == "remove":
        await integration.async_remove_entry(h, e); await settle(h, 3); out.append("removed"); out += cmds(h, n + len(out) - 1)
        w = dict(storage.SAVE_COUNTS); await asyncio.sleep(0.3); out.append(("late_saves", sum(storage.SAVE_COUNTS.values()) - sum(w.values())))
        e = Entry(data=dict(CONF))
    if end == "stop": await settle(h, 8); esc = list(h.escaped); h, e = House({k: v for k, v in h.states._states.items()} if hasattr(h.states, "_states") else st()), Entry(data=dict(CONF))
    else: esc = h.escaped
    n = len(h.writes); await H.ha_setup_entry(integration, h, e); await settle(h)
    c = e.runtime_data; again = cmds(h, n); mode = c._mode; lb = c._legionella.boost_active
    await H.ha_unload_entry(integration, h, e); await settle(h)
    return took, out, again, mode, lb, kept, esc, leaks_(h)
def leaks_(h): return len([t for t in h.tasks if not t.done()])
async def main():
    logging.disable(logging.CRITICAL); feed(); canned("q2")
    for hold in tuple(filter(None, os.environ.get("HOLDS", "").split(","))):
        for end in ("reload", "stop", "remove"):
            try: r = await cell(hold, end)
            except Exception as err: r = (repr(err)[:300],)
            print(hold, end, *r, flush=True)
    for bad in tuple(filter(None, os.environ.get("BAD", "").split(","))):
        for end in ("reload", "stop"):
            try: r = await cell("none", end, bad)
            except Exception as err: r = (repr(err)[:300],)
            print("store", bad, end, *r, flush=True)
if __name__ == "__main__": asyncio.run(main())
