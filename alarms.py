"""The plan's own zone temperatures judged by now's limits, as the rows give them, and by each step's own, as the solve holds them."""
from lib import *
from heatpump_optimizer import away as away_mode
from heatpump_optimizer.zone_solver import zone_configs
from homeassistant.util import dt as dt_util
A = za.ZoneAnswer
now = datetime.now(timezone.utc)
k = 5
said = {f"climate.r{i}": FakeState("heat", attributes={"current_temperature": 20.6, "temperature": 21.0, "hvac_action": "idle"}, last_updated=now - timedelta(minutes=4)) for i in range(k)}
coord, entry = house(tuple(A(f"Zone {i}", (f"climate.r{i}",), "slab" if i % 2 == 0 else "direct", 20.0, day_c=21.0, night_c=19.0) for i in range(k)), said, indoor=20.6)
cycle(coord)
a = attrs(coord, entry)
ctx = coord._ctx
n = dt_util.now()
held = away_mode.held_at(ctx._opt_config, ctx._thermal_params, coord._away_state, coord._floor_widening(), away_mode.holiday_dates(coord.hass, ctx._config.holiday_calendar_entity, n), n)
def band(c, t):
    c = c.in_force_at(t); h = t.hour + t.minute / 60
    return (*c.get_temp_bounds(h, when=t), c.get_comfort_temp(h, when=t))
times = [datetime.fromisoformat(r["t"]) for r in a["forecast"]]
for label, at in (("as if it were 13:00", 13), ("as if it were 02:00", 2)):
    cold = miss = mark = total = 0
    for g, c in zip(ctx._thermal_params.zone_groups, zone_configs(held)):
        lo0, hi0, want0 = band(c, n.replace(hour=at, minute=0))
        for t, v in zip(times, a["zone_forecast"][g.group_id]):
            lo, hi, want = band(c, dt_util.as_local(t) if hasattr(dt_util, "as_local") else t)
            total += 1; r = round(v, 1)
            cold += r < round(lo0, 1) and not r < round(lo, 1); miss += r < round(lo, 1) and not r < round(lo0, 1); mark += abs(want - want0) > 0.05
    print(f"{label}: {total} zone-steps; called too cold by the row's lowest though the solve allows it: {cold}; too cold but not called: {miss}; wanted mark wrong: {mark}; lowest now {lo0}, by step {sorted({round(band(c, t)[0], 2) for t in times})}")
