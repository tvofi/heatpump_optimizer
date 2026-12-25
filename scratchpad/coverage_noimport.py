"""Every level of the D12 population, and what plays it. usage: coverage.py (from the repository's root). Exits 1 on a level nobody placed.
Three kinds of answer: a row of rows.py; `null` = Part 1 returns today's value by name (byte-identical, the d12_no_worse harness proves it);
`void` = a window with it is dropped, the position stays; `none` = no part of the feature reads it."""
import re, subprocess, sys
ROWS = set(__import__("re").findall(r"\"([A-Za-z0-9_]+)\":", open("/root/rev/proto/rows.py").read()))
RULES = [  # first match wins: pattern on the level, kind, rows or reason
 (r"layout=no_valve|mixing_valve_mode=none", "null", "no_valve"), (r"layout=slab_shunt", "null", "not selectable"),
 (r"layout=valve_upper_direct_slab", "null", "direct_slab"), (r"layout=single_tank_valve|mixing_valve_mode=(manual|smart_read)", "row", "measured large one_floor one_rad_large"),
 (r"layout=two_tank_4way", "row", "measured_4way large_4way one_rad_large_4way (one store; with a wood tank of its own: null, wood)"),
 (r"mixing_valve_mode=smart_write|valve_write_target=flow", "row", "measured_flow_write large_flow_write"), (r"valve_write_target=indoor", "none", "written value is the plan's room target, no curve"),
 (r"combi_tank=", "null", "combi"), (r"emitter=floor", "row", "one_floor floor_floor_strong"), (r"emitter=radiators", "row", "one_rad rad_rad_strong"),
 (r"two_zone_mode=(on|auto)", "row", "measured large floor_rad_strong"), (r"two_zone_mode=off", "row", "one_floor one_rad one_rad_mid one_rad_large"),
 (r"tank_volume=min", "row", "measured_100L"), (r"tank_volume=", "row", "measured"), (r"climate=winter_cold", "row", "measured_cold large_cold"), (r"climate=(winter_mild|shoulder)", "row", "measured large"),
 (r"climate=summer|operation_mode=off", "void", "cooling, or no draw to weigh"), (r"operation_mode=", "none", "changes the plan's targets, not the balance"),
 (r"BUFFER_TANK_TEMP_ENTITY=absent", "null", "no_tank"), (r"VALVE_OUTLET_TEMP_ENTITY=absent", "null", "no_outlet, unless the house supply probe is kept"),
 (r"(BUFFER_TANK|VALVE_OUTLET)_TEMP_ENTITY=present", "row", "measured"), (r"(POWER|HEAT_ENERGY|FLOW_METER)_ENTITY=present", "row", "measured measured_heat_low"),
 (r"(POWER|HEAT_ENERGY|FLOW_METER|ENERGY)_ENTITY=", "null", "no_pump_heat when none of them is there"), (r"SPACE_PUMP_ENTITY=present", "void", "hours it reads off"), (r"SPACE_PUMP_ENTITY=absent", "row", "measured_stop large_stop floor_rad_strong_stop measured_night"),
 (r"WOOD_TANK|EXTERNAL_HEAT|wood_", "null", "wood, where a wood furnace is set up"), (r"HYBRID|ROOM_SOURCE|BACKUP_HEATER|CAPACITY_LIMITED", "null", "second_source, where one is set up"), (r"DEFROST_ENTITY=present", "void", "while it defrosts"),
 (r"DHW|VVC|house_size|structure=|era=|foundation=", "row", "measured_hot_water one_rad one_rad_large (draws and house figures; both ends of the emitters)"),
 (r"INDOOR|FLOOR.*TEMP|ROOM_TEMP", "row", "measured (rooms in 0.5 K steps; absent: null, collecting)"),
 (r"unit=|language=|ha_version|price|PRICE|grid_fee|GRID|TIBBER|solar|SOLAR|PV_|IRRADIANCE|house_flow", "none", "not in the balance"),
 (r"heat_curve|HEAT_CURVE|SETPOINT|space_setpoint|FREQ|compressor|SWITCH|DUTY|pump_duty|MODE_ENTITY|ONLINE|FAULT|RETURN_TEMP|SUPPLY_TEMP|COP_ENTITY", "none", "acts through the plan; 3.4 for the fallback set-point"),
 (r"PRESENCE|CALENDAR|SCENARIO|HYSTERESIS|DEFROST|OUTDOOR|WEATHER|WIND|HUMID|WINDOW|HEATING_|MIXING_VALVE|SMART|LOAD|EV_|BATTERY|TARGET|OVERRIDE|AWAY|HOLIDAY|TEMP_ENTITY", "none", "no part of Part 1 reads it"),
]
out = subprocess.run([sys.executable, "-I", "tools/audit/enumerate.py", "d12-cells"], capture_output=True, text=True).stdout
levels = [m[1] for m in re.finditer(r"^level (\S+)", out, re.M)]; lost = []; by = {}
for l in levels:
    hit = next(((k, w) for p, k, w in RULES if re.search(p, l)), None)
    if hit is None: lost.append(l); continue
    by.setdefault(hit, []).append(l.replace("CONF_", ""))
for (k, w), ls in sorted(by.items()):
    if k == "row": assert all(x in ROWS for x in w.split(" (")[0].split()), w
    print(f"{k:4s} | {w} | {len(ls)}: {', '.join(ls)}")
print(f"levels {len(levels)}, placed {len(levels) - len(lost)}"); [print("NOT PLACED", l) for l in lost]
sys.exit(bool(lost))
