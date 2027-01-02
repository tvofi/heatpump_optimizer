"""The weather silent after the forecast has run out, no thermometer: the state's outdoor level beside the plan's first step."""
from rig2 import *
import math
def truth(t): return -5.0 - 0.3 * (t - NOW).total_seconds() / 3600 + 4.0 * math.sin((t - NOW).total_seconds() / 3600 * math.pi / 12)
async def main():
    print("TREE", "head" if HEAD else "base")
    for shown in (True, False):
        hass, entry = LoopHass({}), FakeEntry(data=dict(BASE)); sensors(hass, NOW); dead = [False]
        async def call(domain, service, data=None, blocking=False, return_response=False, **k):
            if service != "get_forecasts": return None
            if dead[0]: return {data["entity_id"]: {"forecast": []}}
            n = dt_util.now().replace(minute=0, second=0, microsecond=0)
            return {data["entity_id"]: {"forecast": [{"datetime": (n + timedelta(hours=k)).isoformat(), "temperature": round(truth(n + timedelta(hours=k)), 2), "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0} for k in range(48)]}}
        hass.services.async_call = call
        def show(h):
            at = NOW + timedelta(hours=h)
            if dead[0] and not shown: hass.states.set("weather.home", FakeState("unavailable", attributes={}, last_updated=at))
            else: hass.states.set("weather.home", FakeState("cloudy", attributes={"temperature": round(truth(at), 2), "temperature_unit": "°C"}, last_updated=at))
        show(0); co = make(hass, entry, NOW)
        for h in (0, 1, 24, 47, 48, 49, 54, 60, 66, 70):
            at = NOW + timedelta(hours=h); dt_util.freeze(at); dead[0] = h >= 1; show(h); sensors(hass, at)
            await co._fetch_weather_forecast(); await settle(hass)
            r = co._update_current_state()
            if asyncio.iscoroutine(r): await r
            mid = at.replace(hour=0, minute=0, second=0, microsecond=0); off = int((at - mid).total_seconds() / 900)
            plan = co._weather_series(96, mid, off)[0]
            print(f"entity {'live  ' if shown else 'silent'} {h:3d} h true {truth(at):6.1f} state {co._current_state.outdoor_temperature:6.1f} plan now {plan[0]:6.1f} plan next 24 h mean {sum(plan[:96]) / 96:6.1f} true mean {sum(truth(at + timedelta(minutes=15 * k)) for k in range(96)) / 96:6.1f}", flush=True)
asyncio.run(main())
