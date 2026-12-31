"""A holiday that starts tomorrow, as Home Assistant shows it: the calendar reads off with the next event's
start_time and end_time until midnight. Closed loop of 30-minute real cycles, the plan as the plant.
RESULT room_at_day_start: the room at the holiday's day start against the holiday's day comfort.
Arms: argv[1] = late (as shipped) | known (null control: the calendar reads on from the start, same dates).
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import FakeState, const, coordinator, datetime, freeze, new_entry, new_hass, solve, timedelta, timezone  # noqa: E402

ARM = sys.argv[1]
MID = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)   # a Thursday
START = MID - timedelta(hours=7)
attrs = {"start_time": "2026-01-15 00:00:00", "end_time": "2026-01-16 00:00:00", "message": "Holiday"}
freeze(START)
hass = new_hass({"calendar.h": FakeState("on" if ARM == "known" else "off", attributes=attrs)})
hass.states.set("sensor.indoor", FakeState("21.0"))
entry = new_entry(hass, data={const.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.h", const.CONF_HOLIDAY_COMFORT_DAY: 23.0,
                              const.CONF_HOLIDAY_COMFORT_NIGHT: 21.0}, entry_id="hkl")
coord = coordinator(hass, entry, START)
coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4), "starts_at": (START + timedelta(hours=h - 2)).isoformat(),
                  "level": "NORMAL"} for h in range(80)]
coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0,
                            "precipitation": 0.0, "humidity": 85.0} for h in range(80)]
room, out = 21.0, {}
for i in range(2 * 20 + 1):
    t = START + timedelta(minutes=30 * i)
    freeze(t)
    hass.states.set("calendar.h", FakeState("on" if ARM == "known" or t >= MID else "off", attributes=attrs))
    hass.states.set("sensor.indoor", FakeState(f"{room:.3f}"))
    solve(coord)
    out[(t - MID).total_seconds() / 3600.0] = room
    room = float(coord._optimization_result.room_temp_trajectory[2])
opt = coord._ctx._opt_config
start = opt.holiday_day_start_hour if opt.holiday_day_start_hour is not None else opt.day_start_hour
print(f"RESULT arm={ARM} day_start={start} comfort=23.0 room_at_day_start={out[float(start)]:.2f} C short={23.0 - out[float(start)]:.2f} K room_12={out[12.0]:.2f} C")
