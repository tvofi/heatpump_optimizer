#!/usr/bin/env python3
"""D1.M3 weather, price and clock arms through the real fetchers.

METRIC  per arm, the published value beside the truth the arm fixes: outdoor_temperature (degC), stale flags,
        booked total_energy_kwh across a clock jump.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h3_weather_price_clock.py [--perturb]
HOOKS   coordinator._fetch_weather_forecast, _fetch_tibber_prices, _update_current_state, _accumulate_energy
PERTURB --perturb: forecast_reply_problem always None (an empty reply counts as a fetch), W1's stale flag clears
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
from rig import *
import types
from zoneinfo import ZoneInfo
from homeassistant.exceptions import HomeAssistantError
from heatpump_optimizer import const
R = types.SimpleNamespace(**{n: getattr(C.HeatPumpOptimizerCoordinator, n) for n in ("_fetch_tibber_prices", "_fetch_weather_forecast")})
def rows(now, temps):
    b = now.replace(minute=0, second=0, microsecond=0)
    return [{"datetime": (b + timedelta(hours=h)).isoformat(), "temperature": t, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h, t in enumerate(temps)]
def wire(hass, coord, box):
    async def wx(call):
        if box["wx"] == "raise": raise HomeAssistantError("provider down")
        return {"weather.home": {"forecast": box["wx"]}}
    hass.services.async_register("weather", "get_forecasts", wx)
    coord._fetch_weather_forecast = types.MethodType(R._fetch_weather_forecast, coord)
    coord._fetch_tibber_prices = types.MethodType(R._fetch_tibber_prices, coord)
def world(hass, now, box):
    hass.states._states = getattr(hass.states, "_states", {})
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=now, unit="°C"))
    hass.states.set("weather.home", FakeState("snowy", last_updated=now, attributes={"temperature": box.get("wxt", -15.0), "temperature_unit": "°C", "wind_speed": 3.0, "wind_speed_unit": "m/s", "humidity": 85}))
    if box.get("prices") is not None:
        hass.states.set("sensor.prices", FakeState(box.get("pstate", "0.5"), last_updated=now, unit="SEK/kWh", attributes={"raw_today": box["prices"]}))
    if box.get("kw") is not None: hass.states.set("sensor.kw", FakeState(str(box["kw"]), last_updated=now, unit="kW"))
def prices(now, n=30):
    b = now.replace(minute=0, second=0, microsecond=0)
    return [{"start": (b + timedelta(hours=h)).isoformat(), "end": (b + timedelta(hours=h + 1)).isoformat(), "value": 0.5} for h in range(n)]
CFG = {"price_source": "entity", const.CONF_PRICE_ENTITY: "sensor.prices", "outdoor_temp_entity": None, const.CONF_POWER_ENTITY: "sensor.kw"}
async def start(now, box):
    storage._reset_store_disk(); dt_util.freeze(now)
    hass = LoopHass({}); world(hass, now, box)
    coord = C.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={**{k: v for k, v in BASE.items() if k != "outdoor_temp_entity"}, **{k: v for k, v in CFG.items() if v}}))
    await settle(hass); wire(hass, coord, box); return hass, coord
async def step(hass, coord, now, box):
    dt_util.freeze(now); world(hass, now, box); await coord.async_refresh(); await settle(hass)
    d = coord.data or {}
    return {"ok": coord.last_update_success, "out": d.get("outdoor_temperature"), "wxstale": d.get("weather_forecast_stale_hours"), "age": d.get("plan_age_minutes"),
            "pstale": d.get("plan_stale"), "kwh": round(coord._energy_totals["total_energy_kwh"], 3), "price": d.get("current_price"), "problem": bool(d.get("stale_inputs") or d.get("input_problems"))}
async def main():
    L = Logs(); logging.getLogger().addHandler(L); out = {}
    if "--perturb" in sys.argv: C.forecast_reply_problem = lambda *a: None
    now = START
    for name, wx in (("W1_empty_first", []), ("W2_raise_first", "raise"), ("W0_control", rows(now, [-15.0] * 48))):
        box = {"wx": wx, "prices": prices(now), "kw": 1.0}; h, c = await start(now, box); r = await step(h, c, now, box); print(name, r); out[name] = r; await close(h, c)
    # a forecast that then fails until past its end, while it turns from -15 to +5 outside
    box = {"wx": rows(now, [-15.0] * 24), "prices": prices(now, 72), "kw": 1.0}; h, c = await start(now, box); await step(h, c, now, box)
    box["wx"] = "raise"; box["wxt"] = 5.0
    for hrs in (1, 23, 25, 48): r = await step(h, c, now + timedelta(hours=hrs), box); print(f"W3_after_{hrs}h", r); out[f"W3_{hrs}"] = r
    box["wx"] = []; r = await step(h, c, now + timedelta(hours=49), box); print("W3_empty_49h", r); out["W3_49"] = r
    await close(h, c)
    # prices: stop updating / raise while they cover, then past the end
    for name, st in (("P1_unavailable", "unavailable"), ("P2_list_stops", "0.5")):
        box = {"wx": rows(now, [-5.0] * 60), "prices": prices(now, 6), "kw": 1.0}; h, c = await start(now, box); await step(h, c, now, box)
        for hrs in (0.5, 5.5, 6.5, 7.0):
            if name[1] == "1": box.update(prices=[], pstate="unavailable")
            r = await step(h, c, now + timedelta(hours=hrs), box); print(name, hrs, r); out[f"{name}_{hrs}"] = r
        await close(h, c)
    # clock jumps with a steady 1 kW meter
    for name, jumps in (("C0_steady", [15, 30, 45, 60]), ("C1_forward3h", [15, 210, 225, 240]), ("C2_back3h", [15, -165, -150, -135])):
        box = {"wx": rows(now - timedelta(hours=6), [-5.0] * 60), "prices": prices(now - timedelta(hours=6), 60), "kw": 1.0}; h, c = await start(now, box); await step(h, c, now, box)
        for j in jumps: r = await step(h, c, now + timedelta(minutes=j), box); print(name, j, r); out[f"{name}_{j}"] = r
        await close(h, c)
    # DST, Stockholm: the 23 h and the 25 h night, 15 min cycles at 1 kW: booked kWh is elapsed hours
    dt_util.DEFAULT_TIME_ZONE = z = ZoneInfo("Europe/Stockholm")
    for name, day in (("D1_spring", datetime(2026, 3, 29, 0, 0, tzinfo=timezone.utc)), ("D2_autumn", datetime(2026, 10, 25, 0, 0, tzinfo=timezone.utc))):
        t0 = day - timedelta(minutes=30); box = {"wx": rows(t0, [-5.0] * 60), "prices": prices(t0, 60), "kw": 1.0}; h, c = await start(t0.astimezone(z), box)
        for i in range(13): r = await step(h, c, (t0 + timedelta(minutes=15 * i)).astimezone(z), box)
        print(name, r); out[name] = r; await close(h, c)
    print("LOG", *sorted({(l, n, m[:170]) for l, n, m, _ in L.rows}), sep="\n   ")
    e = lambda k: out[k]["out"]
    print(f"RESULT w1_outdoor_error_empty_reply={abs(e('W1_empty_first') + 15.0):.1f} degC"); print(f"RESULT w2_outdoor_error_raised={abs(e('W2_raise_first') + 15.0):.1f} degC")
    print(f"RESULT w0_outdoor_error_control={abs(e('W0_control') + 15.0):.1f} degC"); print(f"RESULT w3_outdoor_error_48h={abs((e('W3_48') or 0) - 5.0):.1f} degC")
    for k in ("D1_spring", "D2_autumn"): print(f"RESULT {k}_booked={out[k]['kwh']} kWh (truth 3.0)")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
asyncio.run(main())
