"""The payload of houses with and without zones under odd calendar, presence and return-time states: does it still build, and at what CPU cost?"""
from lib import *
import time, traceback
from heatpump_optimizer.const import CONF_AWAY_PRESENCE_ENTITY, CONF_AWAY_RETURN_ENTITY, CONF_HOLIDAY_CALENDAR_ENTITY
NOW = datetime.now(timezone.utc)
A = za.ZoneAnswer
GROUPS = (A("Ground floor", ("sensor.g",), "slab", 60.0), A("Bedrooms", ("sensor.b",), "direct", 40.0, day_c=19.0), A("Cellar", (), "none", 30.0, day_c=12.0))
S = lambda v, **at: FakeState(v, attributes=at, last_updated=NOW - timedelta(minutes=2))
day = lambda d: (NOW + timedelta(days=d)).strftime("%Y-%m-%d 00:00:00")
CAL = {"none": None, "unavailable": S("unavailable"), "unknown": S("unknown"), "on, no times": S("on"), "on, words": S("on", start_time="soon", end_time="later"),
       "on, numbers": S("on", start_time=5, end_time=7.5), "on, None": S("on", start_time=None, end_time=None), "on, end before start": S("on", start_time=day(1), end_time=day(-3)),
       "on, a day": S("on", start_time=day(0), end_time=day(1)), "on, 40 years": S("on", start_time="2000-01-01 00:00:00", end_time="2040-01-01 00:00:00"),
       "on, year 9999": S("on", start_time=day(0), end_time="9999-12-31 23:59:59"), "on, year 1": S("on", start_time="0001-01-01 00:00:00", end_time=day(1)),
       "off, tomorrow": S("off", start_time=day(1), end_time=day(2)), "on, with zone": S("on", start_time=NOW.isoformat(), end_time=(NOW + timedelta(hours=5)).isoformat())}
AWAY = {"home": None, "away": ("not_home", None), "away, return word": ("not_home", "tonight"), "away, return past": ("not_home", (NOW - timedelta(days=2)).isoformat()),
        "away, return in 3 h": ("not_home", (NOW + timedelta(hours=3)).isoformat()), "away, naive return": ("not_home", (NOW + timedelta(hours=9)).strftime("%Y-%m-%d %H:%M:%S")),
        "away, year 9999": ("not_home", "9999-12-31T23:59:59+00:00"), "presence gone": ("unavailable", "unavailable")}
bad, slow, n = [], [], 0
for zones in ((), GROUPS):
    for cname, cal in CAL.items():
        for aname, away in AWAY.items():
            extra, st = {}, {"sensor.g": S("21.2"), "sensor.b": S("18.9")}
            if cal is not None: extra[CONF_HOLIDAY_CALENDAR_ENTITY] = "calendar.h"; st["calendar.h"] = cal
            if away: extra[CONF_AWAY_PRESENCE_ENTITY] = "person.x"; extra[CONF_AWAY_RETURN_ENTITY] = "input_datetime.r"; st["person.x"] = S(away[0])
            if away and away[1]: st["input_datetime.r"] = S(away[1])
            n += 1; tag = f"{len(zones)} zones, calendar {cname}, {aname}"
            coord, entry = house(zones, {}, extra={**extra, "room_temperature_entities": ["sensor.g", "sensor.b"]}, states=st)
            try:
                light(coord); a = time.process_time()
                for _ in range(3): d = coord._build_data_dict()
                ms = (time.process_time() - a) * 1000 / 3
                if ms > 12: slow.append((tag, round(ms, 1)))
                if bool(d.get("zones")) != bool(zones): bad.append((tag, "rows missing"))
                elif zones:
                    from heatpump_optimizer import zone_solver as zs
                    from homeassistant.util import dt as dt_util
                    now = dt_util.now(); held = zs.zone_configs(coord._solve_hubs(96, banded=True)[0].in_force_at(now)); hour = now.hour + now.minute / 60
                    want = [(round(c.get_comfort_temp(hour, when=now), 2), round(c.get_temp_bounds(hour, when=now)[0], 2)) for c in held]
                    got = [(r["target_c"], r["min_c"]) for r in d["zones"]]
                    if got != want: bad.append((tag, f"{got} for {want}"))
            except Exception as e:  # noqa: BLE001 - the point of the probe
                bad.append((tag, f"{type(e).__name__} {str(e)[:80]} at {traceback.extract_tb(e.__traceback__)[-1].name}"))
print(n, "houses; wrong or raising:", len(bad)); [print("  ", b) for b in bad[:12]]
print("over 12 ms:", len(slow), slow[:8])
