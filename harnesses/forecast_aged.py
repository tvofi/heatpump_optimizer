"""The weather feed fails for 60 h after a 48 h forecast. Metric: planned outdoor and sun, step by step, and what is published.
--null: the same feed 1 h old."""
from common import *
def truth(when):
    """+4 C until 12 h ago, -12 C since."""
    return 4.0 if when < so.NOW - timedelta(hours=12) else -12.0

async def main():
    for sensor in (True, False):
        cfg = base_cfg()
        hass, coord, _ = so.make_hass_and_coord(cfg)
        age = timedelta(hours=1 if "--null" in sys.argv else 60)
        start = (so.NOW - age).replace(minute=0)
        # a mild spell that ends at midday; now it is -12 C
        coord._weather_forecast = [{"datetime": (start + timedelta(hours=i)).isoformat(), "temperature": truth(start + timedelta(hours=i)),
                                    "humidity": 95.0, "wind_speed": 1.0, "solar_irradiance": 350.0 if (start + timedelta(hours=i)).hour in range(9, 15) else 0.0} for i in range(48)]
        coord._solar_radiation_forecast = [r["solar_irradiance"] for r in coord._weather_forecast]
        ent = cfg.get(C.CONF_OUTDOOR_TEMP_ENTITY)
        if ent: put(hass, ent, "-12.0" if sensor else "unavailable", {"unit_of_measurement": "°C"})
        real = hass.services.async_call
        async def fail(d, s, *a, **k):
            if d == "weather": raise RuntimeError("feed down")
            return await real(d, s, *a, **k)
        hass.services.async_call = fail
        await coord._fetch_weather_forecast()
        await coord._update_current_state()
        out, wind, rain, sun, rh = coord._weather_series(96, so.NOW, 0)
        out = list(out) + [out[-1]] * (96 - len(out)); sun = list(sun) + [sun[-1]] * (96 - len(sun))
        night = [s for i, s in enumerate(sun) if (so.NOW + timedelta(minutes=15 * i)).hour in (20, 21, 22, 23, 0, 1, 2, 3)]
        print(f"RESULT sensor={ent if sensor else None} outdoor_h0={out[0]:.1f} h6={out[24]:.1f} h12={out[48]:.1f} h23={out[92]:.1f} true=-12.0 "
              f"state_outdoor={coord._ctx._current_state.outdoor_temperature} night_sun_max={max(night)} humidity={coord._current_humidity()} stale_h={coord.weather_stale_hours()}")
if __name__ == "__main__":
    asyncio.run(main())
