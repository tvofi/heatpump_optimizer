"""A pump that dies, in real coordinators: when the cold alarm and the plan's warning come, by kind of house.
The room really cools (own physics, 67 h time constant, out -10), the plan is the real solve from the reading. A cycle an hour.
usage, from a checkout: PYTHONPATH=tests:tests/hastub python3 dead.py <k>/<n>"""
import asyncio, logging, sys, types
import numpy as np
from datetime import datetime, timedelta, timezone
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt
from heatpump_optimizer import away, notifier, zone_groups as zg
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as K
from golden import coordinator_scenarios
S = coordinator_scenarios()["coord_minimal"]
OWN = {"price_source": "entity", "price_entity": "sensor.p", "indoor_temp_entity": "sensor.i", "outdoor_temp_entity": "sensor.o", "min_temperature": 19.0,
       "target_temperature": 21.0, "max_temperature": 23.0, "optimization_interval": 60, "currency": "SEK", "dhw_enabled": False}
G = lambda i, rooms=(), **k: zg.ZoneGroupSpec(i, i, rooms=rooms, thermal_mass_kwh_per_k=4.0, **k)
def groups(*g): return {"zone_groups": zg.serialize_zone_groups(g)}
HOL = {"holiday_calendar_entity": "calendar.h", "holiday_comfort_temp_day": 16.0, "holiday_comfort_temp_night": 16.0}
ROOMS = ["sensor.r1", "sensor.r2", "sensor.r3"]
HOUSES = {
 "plain": {}, "economy": {"_mode": "economy"}, "away at 16": {"_away": True, "away_temperature": 16.0}, "holiday dates at 16": {"_hol": True, **HOL},
 "groups, first without emitter and min 10": groups(G("garage", ("sensor.r1",), emitter_share=0.0, comfort_min_c=10.0), G("living", ("sensor.r2", "sensor.r3"))) | {"room_temperature_entities": ROOMS},
 "groups, first a bedroom with min 15": groups(G("bed", ("sensor.r1",), comfort_min_c=15.0, comfort_day_c=17.0, comfort_night_c=17.0), G("living", ("sensor.r2", "sensor.r3"))) | {"room_temperature_entities": ROOMS},
 "groups, garage first, each zone read": groups(G("garage", ("sensor.r1",), emitter_share=0.0, comfort_min_c=10.0, sensor_entity="sensor.r1"), G("living", ("sensor.r2", "sensor.r3"), sensor_entity="sensor.r2")) | {"room_temperature_entities": ROOMS},
 "groups, low first zone stays warm, living circuit dies": {"_stuck": True, "room_temperature_entities": ROOMS} | groups(G("bed", ("sensor.r1",), comfort_min_c=15.0, comfort_day_c=17.0, comfort_night_c=17.0), G("living", ("sensor.r2", "sensor.r3"), sensor_entity="sensor.r2")),
 "groups, low first zone, whole pump dies": {"room_temperature_entities": ROOMS} | groups(G("bed", ("sensor.r1",), comfort_min_c=15.0, comfort_day_c=17.0, comfort_night_c=17.0), G("living", ("sensor.r2", "sensor.r3"), sensor_entity="sensor.r2")),
 "groups, small low hall first, living circuit dies": {"_stuck": True, "room_temperature_entities": ROOMS} | groups(G("hall", ("sensor.r1",), comfort_min_c=15.0, comfort_day_c=17.0, comfort_night_c=17.0, area_share=0.05, ua_share=0.05, emitter_share=0.05), G("living", ("sensor.r2", "sensor.r3"), sensor_entity="sensor.r2")),
 "groups, small unheated garage first, pump dies": {"room_temperature_entities": ROOMS} | groups(G("garage", ("sensor.r1",), emitter_share=0.0, comfort_min_c=10.0, area_share=0.05, ua_share=0.05), G("living", ("sensor.r2", "sensor.r3"), sensor_entity="sensor.r2")),
 "dead indoor sensor, room list": {"_dead": True, "room_temperature_entities": ROOMS}, "dead indoor sensor alone": {"_dead": True},
 "economy, holiday, dead sensor, list": {"_mode": "economy", "_hol": True, "_dead": True, **HOL, "room_temperature_entities": ROOMS},
}
def put(h, e, v, now, unit="°C", **a): h.states.set(e, FakeState(str(v), attributes={"unit_of_measurement": unit, **a}, last_updated=now))
async def home(kind, healthy=False, hours=60):
    start = datetime(2027, 1, 11, 6, tzinfo=timezone.utc)
    more = dict(HOUSES[kind]); mode, hol, gone, dead, stuck = (more.pop(k, None) for k in ("_mode", "_hol", "_away", "_dead", "_stuck"))
    cfg = {**{k: v for k, v in S.items() if k not in ("tibber_token", "weather_entity")}, **OWN, **more}
    h = FakeHass(); e = FakeEntry(data=cfg, entry_id="wk"); e.title = "Home"; dt.freeze(start)
    ticks = [0.0]; notifier.time = types.SimpleNamespace(monotonic=lambda: ticks[0]); saves = []
    e.async_create_background_task = lambda hass, coro, name=None, eager_start=True: saves.append(coro)
    c = K(h, e); e.runtime_data = c
    if mode: c._mode = mode
    await notifier.async_setup_notifier(h, e, c)
    low0 = 16.5 if gone or hol else 20.0
    room, when, seen, ok, due, tr = low0, [], 0, 0, {}, []
    for i in range(hours):
        now = start + timedelta(hours=i, seconds=5); ticks[0] = 3600.0 * i; dt.freeze(now); day = now.replace(hour=0, minute=0, second=0)
        if i >= 6 and not healthy: room += (-10.0 - room) / 67.0
        put(h, "sensor.o", -10.0, now)
        if dead and i >= 6: h.states.set("sensor.i", FakeState("unavailable", attributes={}, last_updated=now))
        else: put(h, "sensor.i", 17.5 if stuck else round(room, 1), now)
        for r in ROOMS: put(h, r, 17.5 if stuck and r == "sensor.r1" else round(room, 1), now)
        row = lambda k: {"start": (day + timedelta(hours=k)).isoformat(), "end": (day + timedelta(hours=k + 1)).isoformat(), "value": round(1 + .8 * np.sin(k / 24 * 4 * np.pi), 3)}
        put(h, "sensor.p", 1.0, now, "SEK/kWh", currency="SEK", raw_today=[row(k) for k in range(24)], raw_tomorrow=[row(k) for k in range(24, 48)])
        if gone and i == 0: await c.async_set_away(True, None)
        if hol: h.states.set("calendar.h", FakeState("on", attributes={"start_time": "2027-01-10 00:00:00", "end_time": "2027-01-16 00:00:00", "all_day": True, "message": "away"}, last_updated=now))
        for t in list(getattr(h, "timers", [])):
            if id(t) not in due: due[id(t)] = ticks[0] - 3600.0 + 30.0 + t[0]
            elif due[id(t)] <= ticks[0] and t in h.timers and getattr(t[1], "__module__", "").startswith("heatpump_optimizer.notifier"): h.timers.remove(t); t[1](now)
        await c.async_refresh(); await asyncio.sleep(0); ok += c.last_update_success
        while saves: await saves.pop(0)
        for n, d in h.bus.fired[seen:]:
            n = n.removeprefix("heatpump_optimizer_")
            when.append(f"+{i-6}h at {room:.1f} {n}:{d.get('id') or d.get('predicted_min_c')}" + (f" [{d['message'][-38:]}]" if d.get("id") == "comfort" else ""))
        seen = len(h.bus.fired)
        if "trace" in sys.argv: hz = c.data.get("horizon") or {}; print(i - 6, round(room, 1), "min", c.data.get("min_temperature"), "room", [round(x, 1) for x in (hz.get("room") or [])[:30:3] if x is not None], "zones", {k: [round(x, 1) for x in v[:30:3]] for k, v in (c._optimization_result.zone_temps or {}).items()} if c._optimization_result else None, flush=True)
    print(f"{kind}{' (healthy)' if healthy else ''}: ok {ok}/{hours}, last {room:.1f}, floors {c.comfort_floors_c(dt.now())}, payload {c.data.get('min_temperature')}\n   " + "\n   ".join(when[:9]), flush=True)
async def main():
    if len(sys.argv) > 2 and sys.argv[1] == "one": return await home(next(k for k in HOUSES if sys.argv[2] in k), healthy="healthy" in sys.argv, hours=int(sys.argv[3]))
    k, n = map(int, sys.argv[1].split("/"))
    for kind in list(HOUSES)[k::n]:
        try: await home(kind)
        except Exception as err:
            import traceback; print("ERROR", kind, traceback.format_exc()[-900:], flush=True)
asyncio.run(main())
