"""One day type for a whole plan: Sunday 14:00 to Monday 10:00 with learned weekday and weekend draw habits.

Real 30-minute coordinator cycles; the tank is stepped by the tank model on the planned charge and the TRUE
day's draws. argv: shipped | ahead (each hour takes the day type of its next occurrence), then windows | free.
Null control: `same` as third argument gives both day types one profile, so the two arms must agree.
RESULT monday_min: the lowest tank from 06:00 to 09:00 Monday; dhw_cost: the bought hot water at the price then.
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from rig import FakeState, const, coordinator, datetime, freeze, new_entry, new_hass, solve, timedelta, timezone  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

ARM, WIN, SAME = sys.argv[1], sys.argv[2], "same" in sys.argv
START = datetime(2026, 1, 18, 14, 0, tzinfo=timezone.utc)
freeze(START)
hass = new_hass({})
hass.states.set("sensor.indoor", FakeState("21.0"))
hass.states.set("sensor.tank", FakeState("50.0"))
entry = new_entry(hass, data={const.CONF_DHW_ENABLED: True, const.CONF_DHW_TEMP_ENTITY: "sensor.tank", const.CONF_HEAT_PUMP_MAX_POWER: 2.5,
                              const.CONF_DHW_SCHEDULE_ENABLED: WIN == "windows"}, entry_id="dpa")
coord = coordinator(hass, entry, START)
learner = coord._dhw_learner
wk, we = [0.1] * 24, [0.1] * 24
for h, x in ((6, 7.0), (7, 7.0), (19, 3.0), (20, 3.0)):
    wk[h] = x
for h, x in ((10, 5.0), (11, 5.0), (12, 4.0), (19, 3.0), (20, 3.0)):
    we[h] = x
wk = learner.normalize_profile(wk)
we = wk if SAME else learner.normalize_profile(we)
learner.profile_weekday, learner.profile_weekend, learner.daytype_samples = list(wk), list(we), [60, 60]
learner.hourly_profile = learner.normalize_profile([(5 * a + 2 * b) / 7 for a, b in zip(wk, we)])
if ARM == "ahead":
    real = type(learner).pattern_for

    def ahead(_weekend):
        now = dt_util.now()
        both = [real(learner, False), real(learner, True)]
        out = []
        for h in range(24):
            when = now + timedelta(hours=(h - now.hour) % 24)
            out.append(both[when.weekday() >= 5][h])
        return learner.normalize_profile(out)

    learner.pattern_for = ahead
price = lambda t: 0.5 + 0.6 * (6 <= t.hour < 22) + (0.4 if t.hour in (6, 7, 8, 17, 18, 19) else 0.0)
base = START - timedelta(hours=2)
coord._prices = [{"total": round(price(base + timedelta(hours=h)), 3), "starts_at": (base + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
                 for h in range(80)]
coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": 0.0, "wind_speed": 3.0,
                            "precipitation": 0.0, "humidity": 85.0} for h in range(80)]
room, tank, low, cost, kwh = 21.0, 50.0, 99.0, 0.0, 0.0
model = coord._thermal_model
for i in range(40):
    t = START + timedelta(minutes=30 * i)
    freeze(t)
    hass.states.set("sensor.indoor", FakeState(f"{room:.3f}"))
    hass.states.set("sensor.tank", FakeState(f"{tank:.3f}"))
    solve(coord)
    plan = coord._optimization_result
    true = we if t.weekday() >= 5 else wk
    power = np.asarray(plan.dhw_power_schedule[:2], dtype=float)
    rate = np.full(2, model.params.dhw_draw_power * true[t.hour])
    tank = float(model.simulate_dhw_only(tank, power, np.zeros(2), rate)[-1])
    room = float(plan.room_temp_trajectory[2])
    kwh += float(power.sum()) * 0.25
    cost += float(power.sum()) * 0.25 * price(t)
    if t.weekday() == 0 and 6 <= t.hour < 9:
        low = min(low, tank)
print(f"RESULT arm={ARM} {WIN} same={int(SAME)} monday_min={low:.2f} C (configured {model.params.dhw_min_temp:.0f}) end_tank={tank:.2f} C dhw_kwh={kwh:.2f} dhw_cost={cost:.3f}")
