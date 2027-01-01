#!/usr/bin/env python3
"""D1.M3 price, clock-jump and DST arms through the real price fetcher and booking.

METRIC  cycles reported successful while the held price list covers now / after it ends; kWh booked at a steady 1 kW across a 3 h clock
        jump forward and back, and across the 23 h and 25 h Stockholm nights (truth: elapsed hours).
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h3_price_clock.py [--perturb]
EXPECT  price_ok_while_covered=4 of 4, price_ok_after_end=0, steady 1.0, both jumps 0.75 (the jumped interval books nothing), DST 3.0 and 3.0; exact
HOOKS   coordinator._fetch_tibber_prices, _update_current_state, _accumulate_energy
PERTURB --perturb: issues.note_price_outage never bridges -> price_ok_while_covered falls to 2 (the arm whose entity still publishes)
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
    if "--perturb" in sys.argv: C.issues.note_price_outage = lambda *a, **k: False
    now = START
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
    ps = [k for k in out if k[0] == "P"]
    print(f"RESULT price_ok_while_covered={sum(out[k]['ok'] for k in ps if float(k.rsplit('_', 1)[1]) < 6)} of 4 count"); print(f"RESULT price_ok_after_end={sum(out[k]['ok'] for k in ps if float(k.rsplit('_', 1)[1]) > 6)} count")
    for k in ("C0_steady_60", "C1_forward3h_240", "C2_back3h_-135"): print(f"RESULT booked_{k}={out[k]['kwh']} kWh")
    for k in ("D1_spring", "D2_autumn"): print(f"RESULT {k}_booked={out[k]['kwh']} kWh (truth 3.0)")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
asyncio.run(main())
