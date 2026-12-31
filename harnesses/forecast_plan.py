"""One real solve on a feed that failed 60 h ago (+4 C to its end) against the truth (-12 C). Key: the plan's space energy and coldest room.
--null: the same feed 1 h old. --blind: no outdoor thermometer."""
from common import *
from forecast_aged import truth
async def main():
    cfg = base_cfg(); blind = "--blind" in sys.argv
    hass, coord, _ = so.make_hass_and_coord(cfg)
    U = {"unit_of_measurement": "°C"}
    put(hass, "sensor.indoor", 21.0, U); put(hass, "sensor.dhw", 50.0, U); put(hass, "sensor.outdoor", "unavailable" if blind else -12.0, U)
    start = (so.NOW - timedelta(hours=1 if "--null" in sys.argv else 60)).replace(minute=0)
    coord._weather_forecast = [{"datetime": (start + timedelta(hours=i)).isoformat(), "temperature": truth(start + timedelta(hours=i)),
                                "humidity": 80.0, "wind_speed": 1.0} for i in range(48)]
    coord._solar_radiation_forecast = [0.0] * 48
    day = so.NOW.replace(hour=0, minute=0)
    coord._prices = [{"starts_at": (day + timedelta(hours=h)).isoformat(), "total": 1.0 + 0.5 * (h % 24 in (7, 8, 17, 18, 19))} for h in range(48)]
    coord._weather_fetch_failed("feed down")
    await coord._update_current_state()
    await coord.async_run_optimization()
    r = coord._optimization_result
    names = [n for n in dir(r) if not n.startswith("_") and any(k in n for k in ("power", "energy", "cost"))]
    p = next((getattr(r, n) for n in ("space_power", "power_schedule", "heat_pump_power", "space_power_schedule") if hasattr(r, n)), None)
    room = list(r.room_temp_trajectory)
    print(names)
    print(f"RESULT blind={int(blind)} outdoor_h12={coord._weather_series(96, so.NOW, 0)[0][-1]:.1f} mean_power={None if p is None else round(float(sum(p)) / len(p), 3)} planned_min_room={min(room):.2f} total_cost={getattr(r, 'total_cost', None)}")
asyncio.run(main())
