"""Moments x ends x houses: kWh booked, heartbeat, commands after the end, what is published before the first solve. argv: house names."""
import sys
from lv import *
from house import full_states, House
T0 = datetime(2026, 12, 10, 1, 0, 5, tzinfo=timezone.utc)
ONE = {**BASE, "heat_pump_power_entity": "sensor.p"}
HOUSES = {
 "one_zone": ONE,
 "two_zone_valve": {**ONE, "two_zone_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "upper_floor_temp_entity": "sensor.indoor", "lower_floor_temp_entity": "sensor.r1"},
 "no_meter": {**BASE},
 "no_probe_no_dhw": {k: v for k, v in ONE.items() if "dhw" not in k},
 "hybrid": {**ONE, "hybrid_source_enabled": True, "hybrid_source_capacity_kw": 6.0, "hybrid_source_hold_temp": 45.0, "hybrid_source_cost": 0.9, "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0},
 "control": {**ONE, "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set", "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow", "space_circulation_pump_entity": "switch.circ"},
}
import os
ADV = float(os.environ.get("ADV", "20"))
REPLAY = [0.0]; SAVE = {}
real_save = storage.Store.async_save
async def slow_save(self, data):
    for k, s in SAVE.items():
        if self._key.endswith(k): await asyncio.sleep(s)
    return await real_save(self, data)
storage.Store.async_save = slow_save
async def inline(hass, fn, *a):
    await asyncio.sleep(REPLAY[0] if fn.__name__ == "_hybrid_replay" else 0)
    return fn(*a)
C._await_off_loop = inline
def st(h=None, over=None):
    s = full_states({"sensor.p": "1.5", **(over or {})})
    if h is None: return s
    refresh_states(h)
from house import refresh_states
def kwh():
    d = doc("energy") or {}; l = doc("ledger") or {}
    led = sum(v.get("kwh", 0) for m in (l.get("ledger") or {}).get("months", {}).values() for k, v in (m.get("lines") or {}).items() if k in ("space", "dhw", "spot", "space_spot", "dhw_spot"))
    return round(d.get("total_energy_kwh", -1), 3), round(led, 3), (d.get("last_tick") or "")[11:16]
async def tick(h, c, m):
    dt_util.freeze(T0 + timedelta(minutes=m)); st(h); await c.async_refresh()
async def cell(conf, moment, end):
    storage._reset_store_disk(); SAVE.clear(); REPLAY[0] = 0.0; SOLVE_S[0] = 0.0
    dt_util.freeze(T0); h, e = House(st()), Entry(data=dict(conf))
    await H.ha_setup_entry(integration, h, e); await settle(h)
    c = e.runtime_data
    for m in (30, 60): await tick(h, c, m); await settle(h)
    dt_util.freeze(T0 + timedelta(minutes=72)); st(h); job = None
    if moment == "solve": SOLVE_S[0] = 1.0; job = h.async_create_task(c.async_refresh()); await asyncio.sleep(0.3); dt_util.freeze(T0 + timedelta(minutes=72, seconds=ADV))
    if moment == "save": SAVE["_accuracy"] = 0.6; SAVE["_energy"] = 0.3; job = h.async_create_task(c.async_refresh()); await asyncio.sleep(0.25)
    if moment == "replay1": REPLAY[0] = 1.0
    if moment == "replay6": REPLAY[0] = 6.0
    n0 = len(h.services.calls); t = time.monotonic()
    async def again(k):
        SAVE.clear(); SOLVE_S[0] = 0.0; REPLAY[0] = 0.0
        return k
    if end in ("reload", "reload2"):
        await H.ha_unload_entry(integration, h, e); took = time.monotonic() - t; await again(0); first = kwh()
        after = [(x[1], x[2].get("entity_id")) if isinstance(x, tuple) else str(x)[:80] for x in h.services.calls[n0:]]
        if end == "reload2":
            SOLVE_S[0] = 1.0; await H.ha_setup_entry(integration, h, e); await asyncio.sleep(0.2)
            await H.ha_unload_entry(integration, h, e); SOLVE_S[0] = 0.0
    elif end == "stop":
        await H.ha_stop_event(h); took = time.monotonic() - t; first = kwh(); await again(0); after = []
        await settle(h); h, e = House(st()), Entry(data=dict(conf))
    else:
        took = 0; first = kwh(); after = []; disk = dict(DISK); await again(0)
        await settle(h); await H.ha_unload_entry(integration, h, e); await settle(h); DISK.clear(); DISK.update(disk)
        h, e = House(st()), Entry(data=dict(conf))
    mark = []
    real = C.DataUpdateCoordinator.async_request_refresh
    SOLVE_S[0] = 0.5
    await H.ha_setup_entry(integration, h, e); d = e.runtime_data.data
    mark = (bool(d.get("first_solve_pending_since")), d.get("plan_stale"), d.get("plan_age_minutes"))
    SOLVE_S[0] = 0.0; await settle(h); esc = list(h.escaped)
    await tick(h, e.runtime_data, 102); await settle(h); last = kwh()
    await H.ha_unload_entry(integration, h, e); await settle(h)
    return first, last, round(took, 1), mark, sorted({str(a) for a in after}), esc
async def main():
    logging.disable(logging.ERROR - 1 if os.environ.get("LOG") else logging.CRITICAL); feed()
    for name in sys.argv[1:]:
        canned("q1-" + name)
        for moment in tuple(os.environ.get("MOM", "idle,solve,save").split(",")) + (("replay1", "replay6") if name == "hybrid" else ()):
            for end in ("reload", "reload2", "stop", "kill"):
                try: r = await cell(HOUSES[name], moment, end)
                except Exception as err: r = repr(err)[:200]
                print(name, moment, end, *(r if isinstance(r, tuple) else (r,)), flush=True)
if __name__ == "__main__": asyncio.run(main())
