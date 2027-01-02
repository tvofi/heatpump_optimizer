"""Zones made by the setup form, driven through whole coordinator cycles. Run from a tree's root."""
import asyncio, os, sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import config_flow
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

Z2 = "climate.zone2" if os.environ.get("CLIMATE") else "sensor.zone2"
T0 = datetime(2027, 1, 12, 12, 0, tzinfo=timezone.utc)

async def form(n, base, emitter):
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = FakeHass(); flow._data = dict(base)
    async def done(user_input=None): return {"type": "done"}
    flow.async_step_dhw = done
    await flow.async_step_zone_groups(None)
    rooms = [Z2] + [f"sensor.zone{i}" for i in range(3, n + 1)]
    for i in range(1, n + 1):
        r = await flow.async_step_zone_groups({"room_temperature_entities": rooms, "zone_pick": "add"})
        assert r.get("step_id") in ("zone_group",), r
        r = await flow.async_step_zone_group({"zone_label": f"z{i}", "zone_rooms": [] if i < 2 else [rooms[i - 2]],
            "zone_emitter": emitter, "zone_area_m2": 40.0 if i < 2 else 30.0, "zone_loss_factor": 1.0})
        assert not r.get("errors"), r
    r = await flow.async_step_zone_groups({"room_temperature_entities": rooms, "zone_pick": "done"})
    assert r.get("type") in ("done",), r
    return flow._data

async def run(n, own, t2, outdoor, emitter, lift=False, cycles=int(sys.argv[3])):
    now = [T0]
    dt_util.freeze(now[0])
    base = {"tibber_token": "x", "weather_entity": "weather.home", "dhw_tank_volume": 0.0,
            "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
    cfg = await form(n, base, emitter)
    saved = cfg["zone_groups"]
    assert not any(g.get("sensor_entity") for g in saved)
    if own:  # counterfactual: the same stored zones, each later one naming its thermometer
        for i, g in enumerate(saved[1:], 2):
            g["sensor_entity"] = Z2 if i < 3 else f"sensor.zone{i}"
    if lift:
        cfg["room_lift_enabled"] = True
    hass = FakeHass()
    def temps():
        vals = [("sensor.indoor", 21.0), ("sensor.outdoor", outdoor), ]
        vals += [(f"sensor.zone{i}", 21.0) for i in range(3, n + 1)]
        for eid, v in vals:
            hass.states.set(eid, FakeState(str(v), unit="°C", last_updated=now[0]))
        if Z2.startswith("climate."):
            hass.states.set(Z2, FakeState("heat", last_updated=now[0],
                attributes={"current_temperature": t2, "temperature": 21.0, "hvac_action": "heating"}))
        else:
            hass.states.set(Z2, FakeState(str(t2), unit="°C", last_updated=now[0]))
    temps()
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    hour = T0.replace(minute=0)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                      "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(60)]
    coord._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": float(outdoor),
        "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(-1, 60)]
    async def nothing(): return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nothing
    await asyncio.gather(*getattr(hass, "_tasks", []))
    rows = []
    for c in range(cycles):
        dt_util.freeze(now[0]); temps()
        await coord._async_update_data()
        res = coord._optimization_result
        dt = (res.timestamps[1] - res.timestamps[0]).total_seconds() / 3600
        gid = [g["group_id"] for g in saved]
        rows.append({
            "state": [round(x, 2) for x in coord._current_state.zone_temperatures or ()],
            "plan_start": [round(res.zone_temps[g][0], 2) for g in gid],
            "kwh": round(sum(res.power_schedule) * dt, 2), "kwh3h": round(sum(res.power_schedule[:12]) * dt, 2),
            "kw0": round(res.power_schedule[0], 2), "z2_min": round(min(res.zone_temps[gid[1]]), 2),
            "z2_3h": round(res.zone_temps[gid[1]][12], 2), "cost": round(res.predicted_cost, 2), "status": res.status,
            "horizon_h": len(res.power_schedule) * dt,
        })
        now[0] += timedelta(minutes=30)
    return rows

async def main():
    emitters = sys.argv[1].split(",")
    for emitter in emitters:
        for n in (2, 3):
            for outdoor in [float(x) for x in sys.argv[2].split(",")]:
                a = await run(n, False, 18.0, outdoor, emitter)
                b = await run(n, True, 18.0, outdoor, emitter)
                ctl = await run(n, False, 21.0, outdoor, emitter)
                lift = await run(n, False, 18.0, outdoor, emitter, lift=True)
                for c in sorted({0, 1, int(sys.argv[3]) - 1}):
                    for name, rows in (("form t2=18", a), ("reads t2=18", b), ("form t2=21", ctl), ("form+lift t2=18", lift)):
                        print(f"{emitter} n={n} out={outdoor} cyc={c} {name:16} {rows[c]}")
                print(f"{emitter} n={n} out={outdoor} SUMMARY kwh per cycle form={[r['kwh'] for r in a]} reads={[r['kwh'] for r in b]} form21={[r['kwh'] for r in ctl]}")
                sys.stdout.flush()
asyncio.run(main())
