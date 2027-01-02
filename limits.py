"""Does the published row carry what the drawing needs? Each row beside the band the solve holds the same zone to."""
from lib import *
from heatpump_optimizer import away as away_mode
from heatpump_optimizer.zone_solver import zone_configs
from homeassistant.util import dt as dt_util
A = za.ZoneAnswer
def ans(k):
    return tuple(A(f"Zone {i}", (f"sensor.room_{i}",), "slab" if i % 3 == 0 else "direct" if i % 3 == 1 or k < 3 else "none", 20.0 + i, day_c=12.0 if (i % 3 == 2 and k >= 3) else 20.0 + i % 3, night_c=None) for i in range(k))
for k in (1, 2, 3, 8):
    said = {f"sensor.room_{i}": 20.0 + 0.1 * i for i in range(k)}
    coord, entry = house(ans(k), said)
    light(coord)
    ctx = coord._ctx
    now = dt_util.now()
    held = away_mode.held_at(ctx._opt_config, ctx._thermal_params, coord._away_state, coord._floor_widening(), away_mode.holiday_dates(coord.hass, ctx._config.holiday_calendar_entity, now), now)
    rows = coord.data["zones"]
    own = zone_configs(held)
    print(k, "zones: keys", sorted(rows[0]))
    for r, c in zip(rows, own):
        lo, hi = c.get_temp_bounds(now.hour, when=now)
        print("   ", r["label"], "| row min", r["min_c"], "wanted", r["target_c"], "max", r.get("max_c", "ABSENT"), "| solve min", round(lo, 2), "max", round(hi, 2), "| heated", r["heated"], "measured", r["measured"], "age", r["age_minutes"])
