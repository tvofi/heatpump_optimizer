"""What the zone rows say of the target and the floor, beside what the solve of the same cycle holds, per mode."""
from lib import *
from datetime import date
from heatpump_optimizer import zone_solver as zs, away as aw
from heatpump_optimizer.const import *
from homeassistant.util import dt as dt_util
A = za.ZoneAnswer
ans = (A("Ground floor", ("sensor.g1",), "slab", 60.0, day_c=21.0, night_c=20.0),
       A("Bedrooms", ("sensor.b1",), "direct", 40.0, day_c=19.0),
       A("Cellar", ("sensor.c1",), "none", 30.0, day_c=12.0))
said = {"sensor.g1": 21.2, "sensor.b1": 19.4, "sensor.c1": 12.6}

def compare(name, coord):
    data = coord._build_data_dict()
    now = dt_util.now()
    cfg = coord._solve_hubs(96, banded=True)[0]
    held = [rooms._comfort_at(c, now) for c in zs.zone_configs(cfg.in_force_at(now))]
    print(f"{name}: house min_temperature published {data.get('min_temperature')}, mode {coord._mode}, away {coord._away_state.active}")
    for row, (_h, t, f) in zip(data["zones"], held):
        flag = "" if abs(row["target_c"] - t) < 0.006 and abs(row["min_c"] - f) < 0.006 else "   <-- differs"
        print(f"   {row['group_id']:13s} row target {row['target_c']:5.2f} floor {row['min_c']:5.2f} | the solve holds {t:5.2f} / {f:5.2f}{flag}")

def fresh(extra=None, states=None):
    coord, entry = house(ans, said, extra=extra, states=states)
    asyncio.run(coord._async_update_data())
    return coord

print("now", dt_util.now())
coord = fresh(); compare("at home", coord)
coord = fresh({CONF_AWAY_TEMPERATURE: 16.0})
asyncio.run(coord.async_set_away(True, None)) if hasattr(coord, "async_set_away") else None
asyncio.run(coord._async_update_data()); compare("away, no return time", coord)
coord = fresh(); coord._mode = MODE_ECONOMY; compare("economy", coord)
today = dt_util.now().date()
cal = {"calendar.holidays": FakeState("on", attributes={"start_time": f"{today} 00:00:00", "end_time": f"{today + timedelta(days=1)} 00:00:00"})}
coord = fresh({CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.holidays", CONF_HOLIDAY_COMFORT_DAY: 17.0, CONF_HOLIDAY_COMFORT_NIGHT: 16.5}, cal)
compare("holiday calendar", coord)
