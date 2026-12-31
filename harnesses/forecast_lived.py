"""A house with no outdoor thermometer lives through the end of its held forecast. Metric: planned outdoor just before and 12 h after the end.
--sensor: with a thermometer (null: the last covered hour is the same with and without the repair)."""
from common import *
async def main():
    sensor = "--sensor" in sys.argv
    hass, coord, _ = so.make_hass_and_coord(base_cfg())
    U = {"unit_of_measurement": "°C"}; end = so.NOW
    coord._weather_forecast = [{"datetime": (end - timedelta(hours=h)).isoformat(), "temperature": -8.0 if h < 6 else 2.0, "wind_speed": 4.0} for h in range(48, 0, -1)]
    coord._solar_radiation_forecast = [0.0] * 48
    out = []
    for h in (-1, 0, 12):
        now = end + timedelta(hours=h, minutes=5); dt_util.freeze(now)
        put(hass, "sensor.outdoor", -12.0 if sensor else "unavailable", U)
        await coord._update_current_state()
        mid = now.replace(hour=0, minute=0, second=0, microsecond=0)
        t, wind, *_ = coord._weather_series(96, mid, int((now - mid).total_seconds() // 900))
        out.append((h, round(t[0], 1), round(t[-1], 1), wind[-1]))
    print("RESULT (hours past the end, first step C, last step C, wind m/s)", out)
asyncio.run(main())
