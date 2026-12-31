"""Room temperature at and after a stated return, against the comfort in force then.

Closed loop of 30-minute real coordinator cycles, the published plan as the plant, from --lead h before a Thursday
12:00 return to 4 h after it (the calendar reads off from the return).
argv: shipped | ramp (in memory: no setback end inside the plan, so the configured band returns with the recovery,
the rule before the planned end) | home (null control: nobody away, the room starts at comfort).
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import FakeState, const, coordinator, datetime, freeze, new_entry, new_hass, save, solve, timedelta, timezone  # noqa: E402
from heatpump_optimizer import away as away_mode  # noqa: E402

ARM = sys.argv[1]
LEAD = int(sys.argv[2]) if len(sys.argv) > 2 else 16
CW = float(sys.argv[3]) if len(sys.argv) > 3 else None
if ARM == "ramp":
    away_mode._planned_end = lambda *_a: None
RETURN = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
START = RETURN - timedelta(hours=LEAD)
freeze(START)
room = 21.0 if ARM == "home" else 16.0
trip = {"start_time": (START - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S"), "end_time": RETURN.strftime("%Y-%m-%d %H:%M:%S")}
hass = new_hass({"calendar.away": FakeState("off" if ARM == "home" else "on", attributes=trip)})
hass.states.set("sensor.indoor", FakeState(f"{room}"))
entry = new_entry(hass, data={} if CW is None else {const.CONF_COMFORT_WEIGHT: CW}, entry_id="arr")
save(hass, entry, "away", {const.CONF_AWAY_PRESENCE_ENTITY: "calendar.away", const.CONF_AWAY_TEMPERATURE: 16.0}, after_save=const.AFTER_SAVE_CLOSE)
coord = coordinator(hass, entry, START)
coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4), "starts_at": (START + timedelta(hours=h - 2)).isoformat(), "level": "NORMAL"} for h in range(80)]
coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(80)]
seen, kwh, cost = {}, 0.0, 0.0
for i in range(2 * (LEAD + 4) + 1):
    t = START + timedelta(minutes=30 * i)
    freeze(t)
    if t >= RETURN:
        hass.states.set("calendar.away", FakeState("off", attributes={}))
    hass.states.set("sensor.indoor", FakeState(f"{room:.3f}"))
    solve(coord)
    r = coord._optimization_result
    seen[(t - RETURN).total_seconds() / 3600.0] = room
    room = float(r.room_temp_trajectory[2])
    for k in (0, 1):
        kwh += r.power_schedule[k] * 0.25
        cost += r.power_schedule[k] * 0.25 * coord._prices[int((t - START).total_seconds() // 3600) + 2]["total"]
o = coord._ctx._opt_config
print(f"RESULT arm={ARM} min={o.min_temp} comfort={o.get_comfort_temp(12.0, when=RETURN)} weight={o.comfort_weight} room -4h={seen[-4.0]:.2f} at_return={seen[0.0]:.2f} +2h={seen[2.0]:.2f} +4h={seen[4.0]:.2f} kwh={kwh:.1f} cost={cost:.2f}")
