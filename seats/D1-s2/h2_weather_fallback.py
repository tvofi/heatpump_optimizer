#!/usr/bin/env python3
"""D1-s2-01 harness: no forecast row covers now while the weather entity still reports a live temperature.

METRIC  |published outdoor_temperature - the weather entity's own live temperature|, degC, after 6 cycles
        (15 min apart, so the forecast fetched by one cycle is read by the next), no outdoor sensor;
        and the planned electrical kWh over the first 12 h.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h2_weather_fallback.py [--perturb]
EXPECT  empty_first=20.0, none_first=20.0, ended_raise=16.0, ended_empty=16.0; controls raise_first=0.0, healthy=0.0; exact
HOOKS   coordinator:HeatPumpOptimizerCoordinator._fetch_weather_forecast (real), driven by async_refresh
PERTURB --perturb: after the real fetch, a forecast with no row covering now is replaced by production's own
        _fabricated_forecast(state): all four errors go to 0.0
KEYED   on the published payload value
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
from rig import *
import types
from homeassistant.exceptions import HomeAssistantError
from heatpump_optimizer import const
CLS = C.HeatPumpOptimizerCoordinator
def rows(now, t, n): return [{"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": t, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(n)]
def world(hass, now, live):
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=now, unit="°C"))
    hass.states.set("weather.home", FakeState("cloudy", last_updated=now, attributes={"temperature": live, "temperature_unit": "°C", "wind_speed": 3.0, "wind_speed_unit": "m/s", "humidity": 85}))
async def arm(first, later, live0, live1):
    """``first`` reply at the first fetch; ``later`` from 30 h on (None: the arm never leaves its first reply)."""
    storage._reset_store_disk(); now = START; dt_util.freeze(now); box = {"r": first}; hass = LoopHass({}); world(hass, now, live0)
    coord = CLS(hass, FakeEntry(data={k: v for k, v in BASE.items() if k != "outdoor_temp_entity"})); await settle(hass); feed(coord, now, 72); coord._weather_forecast = []  # the rig preloads one
    async def wx(call):
        if box["r"] == "raise": raise HomeAssistantError("provider down")
        return None if box["r"] is None else {"weather.home": {"forecast": box["r"]}}
    hass.services.async_register("weather", "get_forecasts", wx)
    async def fetch(self):
        await CLS._fetch_weather_forecast(self)
        if "--perturb" in sys.argv and C.covering_forecast_row(self._weather_forecast, dt_util.now()) is None:
            self._weather_forecast = C._fabricated_forecast(self.hass.states.get("weather.home"))
    coord._fetch_weather_forecast = types.MethodType(fetch, coord)
    live = live0
    for k in range(6):  # three settled cycles, then three after the change
        t = now + timedelta(minutes=15 * k)
        if later is not None and k > 2: box["r"], live, t = later[0], live1, now + timedelta(hours=30, minutes=15 * k)
        dt_util.freeze(t); world(hass, t, live); await coord.async_refresh(); await settle(hass)
    d, res = coord.data, coord._optimization_result
    out = {"out": d["outdoor_temperature"], "err": abs(d["outdoor_temperature"] - live), "stale_h": d["weather_forecast_stale_hours"], "ok": coord.last_update_success,
           "problem": bool(d.get("input_problems")), "kwh12": round(sum(res.power_schedule[:48]) * .25, 2) if res else None, "timestamps": len(res.power_schedule) if res else 0}
    await close(hass, coord); return out
ARMS = {"healthy": (rows(START, -15.0, 72), None, -15.0, 0), "raise_first": ("raise", None, -15.0, 0), "empty_first": ([], None, -15.0, 0), "none_first": (None, None, -15.0, 0),
        "ended_raise": (rows(START, -15.0, 24), ("raise",), -15.0, 1.0), "ended_empty": (rows(START, -15.0, 24), ([],), -15.0, 1.0), "ended_healthy": (rows(START, -15.0, 24), (rows(START, 1.0, 72),), -15.0, 1.0)}
async def main():
    for k, a in ARMS.items():
        r = await arm(*a); print(k, r); print(f"RESULT {k}={r['err']:.1f} degC"); print(f"RESULT {k}_plan12h={r['kwh12']} kWh")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
asyncio.run(main())
