"""Odd weather entity states: what the look at the entity and the whole read of the cycle do with them."""
from rig2 import *
import math, traceback
from homeassistant.util import dt as _d
odd = {"none state": None, "no attributes": FakeState("cloudy", attributes={}), "text temperature": {"temperature": "abc", "temperature_unit": "°C"}, "list temperature": {"temperature": [1], "temperature_unit": "°C"},
       "nan": {"temperature": float("nan"), "temperature_unit": "°C"}, "inf": {"temperature": float("inf"), "temperature_unit": "°C"}, "huge": {"temperature": 1e308, "temperature_unit": "°F"}, "bool": {"temperature": True, "temperature_unit": "°C"},
       "no unit": {"temperature": -5.0}, "unit None": {"temperature": -5.0, "temperature_unit": None}, "unit list": {"temperature": -5.0, "temperature_unit": ["°C"]}, "unit dict": {"temperature": -5.0, "temperature_unit": {"a": 1}}, "unit number": {"temperature": -5.0, "temperature_unit": 7},
       "fahrenheit": {"temperature": 5.0, "temperature_unit": "°F"}, "kelvin": {"temperature": 258.15, "temperature_unit": "K"}, "wind unit list": {"temperature": -5.0, "temperature_unit": "°C", "wind_speed": 3.0, "wind_speed_unit": ["km/h"]},
       "wind unit odd": {"temperature": -5.0, "temperature_unit": "°C", "wind_speed": 3.0, "wind_speed_unit": "furlong"}, "wind text": {"temperature": -5.0, "temperature_unit": "°C", "wind_speed": "x", "wind_speed_unit": "km/h"}, "comma": {"temperature": "-5,0", "temperature_unit": "°C"},
       "precip unit list": {"temperature": -5.0, "temperature_unit": "°C", "precipitation_unit": ["mm"]}}
async def main():
    print("TREE", "head" if HEAD else "base")
    for name, a in odd.items():
        st = FakeState("cloudy", attributes=a, last_updated=NOW) if isinstance(a, dict) else a
        hass, entry = LoopHass({}), FakeEntry(data=dict(BASE)); sensors(hass, NOW)
        weather(hass, NOW, -5.0, {"weather.home": {"forecast": []}})
        if st is not None: hass.states.set("weather.home", st)
        else: hass.states._s.pop("weather.home", None) if hasattr(hass.states, "_s") else None
        out = []
        co = make(hass, entry, NOW)
        for what, run in (("read", co._update_current_state), ("fetch", co._fetch_weather_forecast)):
            try: await run(); out.append(f"{what} ok")
            except Exception as e: out.append(f"{what} RAISED {type(e).__name__}: {str(e)[:60]}")
        s = co._ctx._current_state.outdoor_temperature
        print(f"{name:18s} outdoor={s!s:8} {out}", flush=True)
asyncio.run(main())
