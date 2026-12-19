"""Own lens-2 harness for D17-k1-C3.
Doc: docs/how-it-works.md:1017-1021,1029-1030 -- 'Knowing when the house must be comfortable again lets the
recovery heat be bought ... beforehand'; 'the ramp begins a full estimated recovery duration plus an hour's
margin before the stated return'. The recovery duration is the time to reach the comfort in force at the return.
Metric: published away_recovery_hours after one real cycle at Friday 22:00 (weekday night), away from a calendar
event ending Saturday 12:00 (a weekend day hour). Sensitivity test without any formula of my own:
 dS_weekend = hours(weekend_day=25) - hours(weekend_day=21)   [comfort in force at return: must move]
 dS_weeknight = hours(weekday_night=21) - hours(weekday_night=17) [comfort NOT in force at return: must not move]
Run at 3 indoor starts (14, 16, 18 C).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from own_rig import build, cycle, const
from datetime import datetime, timedelta, timezone
NOW = datetime(2026, 1, 16, 22, 0, tzinfo=timezone.utc)   # Friday
RET = datetime(2026, 1, 17, 12, 0, tzinfo=timezone.utc)   # Saturday
assert NOW.weekday() == 4 and RET.weekday() == 5

def hours(indoor, wd_night=19.0, we_day=21.0):
    st = {"sensor.indoor": str(indoor), "sensor.outdoor": "-5.0",
          "calendar.trip": "on"}
    hass, e, c = build(NOW, st, options={
        const.CONF_AWAY_PRESENCE_ENTITY: "calendar.trip", const.CONF_AWAY_TEMPERATURE: 14.0,
        const.CONF_COMFORT_TEMP_DAY_WEEKEND: we_day, const.CONF_COMFORT_TEMP_NIGHT_WEEKEND: we_day - 1,
        const.CONF_COMFORT_TEMP_NIGHT: wd_night,
    }, outdoor=-5.0, eid=f"c3{indoor}{wd_night}{we_day}")
    from harness import FakeState
    hass.states.set("calendar.trip", FakeState("on", attributes={
        "start_time": (NOW - timedelta(days=4)).strftime("%Y-%m-%d %H:%M:%S"),
        "end_time": RET.strftime("%Y-%m-%d %H:%M:%S")}))
    d = cycle(c)
    return float(d.get("away_recovery_hours") or 0.0), d.get("away_active"), d.get("away_return_time"), c._ctx._opt_config

moved_we = moved_wn = 0
for indoor in (14.0, 16.0, 18.0):
    a = hours(indoor, we_day=21.0); b = hours(indoor, we_day=25.0)
    n1 = hours(indoor, wd_night=17.0); n2 = hours(indoor, wd_night=21.0)
    cfg = b[3]
    print(f"RESULT indoor={indoor} away_active={a[1]} return={a[2]} comfort_at_return(we_day=25)={cfg.get_comfort_temp(12.0, when=RET):.1f} "
          f"comfort_now={cfg.get_comfort_temp(22.0, when=NOW):.1f} hours_we21={a[0]:.2f} hours_we25={b[0]:.2f} "
          f"hours_wn17={n1[0]:.2f} hours_wn21={n2[0]:.2f}")
    moved_we += abs(b[0] - a[0]) > 0.05
    moved_wn += abs(n2[0] - n1[0]) > 0.05
print(f"RESULT estimate_moves_with_comfort_at_return={moved_we}/3 estimate_moves_with_comfort_now_only={moved_wn}/3")
