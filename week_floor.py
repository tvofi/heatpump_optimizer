"""Healthy homes for 168 h through the real coordinator, notifier and issues: every message, by kind of house and season.
The house follows the plan's own trajectory with a disturbance (0.15 K a cycle); a cycle every 2 h. usage: week.py <part>/<parts>"""
import asyncio, logging, sys, time, types
import numpy as np
from datetime import datetime, timedelta, timezone
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt
from heatpump_optimizer import away, notifier
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as K
from golden import coordinator_scenarios
S = coordinator_scenarios()
OWN = {"price_source": "entity", "price_entity": "sensor.p", "indoor_temp_entity": "sensor.i", "outdoor_temp_entity": "sensor.o", "min_temperature": 19.0,
       "target_temperature": 21.0, "max_temperature": 23.0, "optimization_interval": 120, "currency": "SEK", "dhw_enabled": False}
TANK = {"dhw_enabled": True, "dhw_temp_entity": "sensor.w", "dhw_tank_volume": 200.0, "dhw_setpoint": 52.0, "dhw_min_temperature": 42.0, "dhw_windows": "06:00-08:30, 17:00-22:00"}
TWO = {"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07}
KINDS = {"one floor": {}, "tank": TANK, "tank, disinfection": {**TANK, "dhw_legionella_enabled": True}, "two floors, both read": {**TWO, "lower_floor_temp_entity": "sensor.l"},
         "two floors, one read": TWO, "combi store": {**TANK, "dhw_combi_tank_enabled": True, "combi_store": "layered", "buffer_tank_volume": 500.0},
         "buffer tank": {"buffer_tank_volume": 500.0}, "room list, no indoor sensor": {"indoor_temp_entity": None, "room_temperature_entities": ["sensor.r1", "sensor.r2", "sensor.r3"]},
         "Off window every night": {"quiet_off_windows": "23:00-05:00"}, "tariff, PV, tank": {**TANK, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0, "pv_enabled": True, "pv_peak_kw": 8.0}}
SEASONS = {"winter": (datetime(2027, 1, 11), -8.0, 4.0), "spring": (datetime(2027, 4, 12), 6.0, 5.0), "summer": (datetime(2027, 7, 12), 19.0, 6.0), "autumn": (datetime(2027, 10, 11), 5.0, 4.0)}
def put(h, e, v, now, unit="°C", **a):
    h.states.set(e, FakeState(str(v), attributes={"unit_of_measurement": unit, **a}, last_updated=now))
async def home(kind, season, seed, gone):
    start, mean, swing = SEASONS[season]; start = start.replace(tzinfo=timezone.utc); rng = np.random.default_rng(seed)
    cfg = {**{k: v for k, v in S["coord_minimal"].items() if k not in ("tibber_token", "weather_entity")}, **OWN, **KINDS[kind]}
    mode = cfg.pop("_mode", None); h = FakeHass(); e = FakeEntry(data=cfg, entry_id="wk"); e.title = "Home"; dt.freeze(start)
    ticks = [0.0]; notifier.time = types.SimpleNamespace(monotonic=lambda: ticks[0])
    saves = []; e.async_create_background_task = lambda hass, coro, name=None, eager_start=True: saves.append(coro)
    c = K(h, e); e.runtime_data = c
    if mode: c._mode = mode
    if c._ctx._config.indoor_temp_entity is None: pass
    await notifier.async_setup_notifier(h, e, c)
    seen, when = 0, []
    room, low, tank, due, ok, colds = 21.0, 20.5, 50.0, {}, 0, 0
    for i in range(37):
        now = start + timedelta(hours=2 * i, seconds=5); ticks[0] = 7200.0 * i; dt.freeze(now); day = now.replace(hour=0, minute=0, second=0)
        out = mean + swing * np.sin(2 * np.pi * (now.hour - 9) / 24) + 2 * np.sin(i / 11)
        put(h, "sensor.i", round(room, 1), now); put(h, "sensor.o", round(out, 1), now); put(h, "sensor.w", round(tank, 1), now); put(h, "sensor.l", round(low, 1), now)
        for k in (1, 2, 3): put(h, f"sensor.r{k}", round(room + .3 * (k - 2), 1), now)
        row = lambda k: {"start": (day + timedelta(hours=k)).isoformat(), "end": (day + timedelta(hours=k + 1)).isoformat(), "value": round(1 + .8 * np.sin(k / 24 * 4 * np.pi) + .3 * ((k // 24 + day.day) % 3), 3)}
        put(h, "sensor.p", 1.0, now, "SEK/kWh", currency="SEK", raw_today=[row(k) for k in range(24)], raw_tomorrow=[row(k) for k in range(24, 48)])
        if gone: c._away_state = away.AwayState(active=True, setback_temperature=16., target_temperature=16.) if 24 <= 2 * i < 84 else None or away.AwayState()
        for entry in list(getattr(h, "timers", [])):
            if id(entry) not in due: due[id(entry)] = ticks[0] - 7200.0 + 30.0 + entry[0]
            elif due[id(entry)] <= ticks[0] and entry in h.timers and getattr(entry[1], "__module__", "").startswith("heatpump_optimizer.notifier"):
                h.timers.remove(entry); entry[1](now)
        d1, d2 = start + timedelta(days=2), start + timedelta(days=5)
        h.states.set("calendar.h", FakeState("on" if d1 <= now < d2 else "off", attributes={"start_time": d1.strftime("%Y-%m-%d %H:%M:%S"), "end_time": d2.strftime("%Y-%m-%d %H:%M:%S"), "all_day": True, "message": "away"}, last_updated=now))
        await c.async_refresh(); await asyncio.sleep(0); ok += c.last_update_success
        while saves: await saves.pop(0)
        r = c._optimization_result
        def move(v, t, sd): return v + (t[min(8, len(t) - 1)] - t[0] if t is not None and len(t) else 0.0) + rng.normal(0, sd)
        if r is not None:
            two = len(r.upper_temp_trajectory or []) > 1
            room = move(room, r.upper_temp_trajectory if two else r.room_temp_trajectory, .15); low = move(low, r.lower_temp_trajectory, .15)
            tank = float(np.clip(move(tank, r.dhw_temp_trajectory, .5), 20, 70))
        for n, d in h.bus.fired[seen:]: when.append((f"{i*2/24:.1f}d", n.removeprefix("heatpump_optimizer_"), d.get("message") or d.get("predicted_min_c")))
        seen = len(h.bus.fired)
        colds += notifier._NOTIFIERS["wk"]._cold.standing
    said = [(d["id"], d["urgency"], d["message"][:90]) for n, d in h.bus.fired if n == notifier.EVENT_MESSAGE]
    old = [n.removeprefix("heatpump_optimizer_") for n, d in h.bus.fired if n != notifier.EVENT_MESSAGE]
    if "hol" in sys.argv: print(when)
    print(f"{season:7s} {kind:28s} away={int(gone)} ok {ok}/37 end room {room:.1f} tank {tank:.1f} cold {colds} | messages {len(said)} {said} | old events {old}", flush=True)
async def main():
    k, n = map(int, sys.argv[1].split("/"))
    if "hol" in sys.argv:
        KINDS.clear(); KINDS["economy mode"] = {"_mode": "economy"}; KINDS["night drop 2 K"] = {"night_min_offset": 2.0}; KINDS["night drop 1 K"] = {"night_min_offset": 1.0}
        return await home(list(KINDS)[k], "winter", 0, False)
    jobs = [(kind, season, j, False) for season in SEASONS for j, kind in enumerate(KINDS)] + [(kind, "winter", 50 + j, True) for j, kind in enumerate(list(KINDS)[:4])]
    for job in jobs[k::n]:
        try: await home(*job)
        except Exception as err:  # noqa: BLE001
            import traceback; print("ERROR", job, repr(err)[:300], traceback.format_exc()[-600:], flush=True)
asyncio.run(main())
