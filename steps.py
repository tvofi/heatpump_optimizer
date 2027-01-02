"""What the wanted temperature, the floor and the ceiling of each zone do over the plan, and what publishing them costs."""
from lib import *
from heatpump_optimizer import away as away_mode
from heatpump_optimizer.zone_solver import zone_configs
from homeassistant.util import dt as dt_util
A = za.ZoneAnswer
def size(v): return len(json.dumps(v, ensure_ascii=False, separators=(",", ":")).encode())
def ans(k, night):
    return tuple(A((f"Zone {i:02d} " + "\u00f6\u00e4 langes Zimmer im Obergeschoss hinten")[:40], (f"climate.room_{i}",), "slab" if i % 3 == 0 else "direct", 20.0 + i, day_c=20.0 + i % 3, night_c=(18.0 + i % 3) if night else None) for i in range(k))
def band(c, t):
    c = c.in_force_at(t); h = t.hour + t.minute / 60
    lo, hi = c.get_temp_bounds(h, when=t)
    return round(c.get_comfort_temp(h, when=t), 2), round(lo, 2), round(hi, 2)
for k, night in ((1, True), (8, False), (8, True), (32, True)):
    now = datetime.now(timezone.utc)
    said = {f"climate.room_{i}": FakeState("heat", attributes={"current_temperature": 20.2, "temperature": 21.0, "hvac_action": "idle"}, last_updated=now - timedelta(minutes=4)) for i in range(k)}
    coord, entry = house(ans(k, night), said)
    light(coord)
    ctx = coord._ctx
    n = dt_util.now()
    held = away_mode.held_at(ctx._opt_config, ctx._thermal_params, coord._away_state, coord._floor_widening(), away_mode.holiday_dates(coord.hass, ctx._config.holiday_calendar_entity, n), n)
    start = n.replace(minute=n.minute // 15 * 15, second=0, microsecond=0)
    for steps in (96, 192):
        full, runs, wrong = {}, {}, 0
        for g, c in zip(ctx._thermal_params.zone_groups, zone_configs(held)):
            rows = [band(c, start + timedelta(minutes=15 * s)) for s in range(steps)]
            full[g.group_id] = rows
            runs[g.group_id] = [[s, *r] for s, r in enumerate(rows) if not s or r != rows[s - 1]]
            wrong += sum(1 for r in rows if r[0] != rows[0][0])
        print(f"{k} zones, own night figure {night}, {steps} steps: rows {size(coord.data['zones'])} B; wanted+lowest+highest every step {size(full)} B, only where they change {size(runs)} B ({max(len(v) for v in runs.values())} entries a zone at most); steps where now's wanted value is not the step's: {wrong} of {k * steps}; floor moves: {len({r[1] for v in full.values() for r in v[:1]})} first, {max(len({r[1] for r in v}) for v in full.values())} values in one zone")
    heat = {g.group_id: "".join("1" if (s // 7 + i) % 3 == 0 else "0" for s in range(192)) for i, g in enumerate(ctx._thermal_params.zone_groups)}
    print("   takes heat, 192 steps, one character a step:", size(heat), "B; as [start, steps] runs:", size({g: [[s, 7] for s in range(0, 192, 21)] for g in heat}), "B")
    print("   max_c and problem in every row:", size([{**r, "max_c": 23.0, "problem": "missing_entity"} for r in coord.data["zones"]]) - size(coord.data["zones"]), "B more")
