"""Shows a few answers of the sensor rows, so that 'no difference' is not two refusals alike."""
import sys
import traceback

sys.argv = ["x", sys.argv[1], sys.argv[2]]
import number_door_diff as d

LABELS = ("text 21.5", "spaces", "a comma", "a unit", "unavailable", "text nan", "text 1e400", "minus zero", "True", "10**400")
for unit in (None, "°C", "°F", "K", "W", "kW", "MW", "Wh", "kWh", "MWh", "furlong"):
    for method in ("read", "read_power_kw"):
        key = "indoor_temp_entity" if method in ("read",) else "power_entity"
        got = {name: d.said(lambda p, v: d.reading(p, v, unit, key, method), d.P["after"], d.VALUES[name]) for name in LABELS}
        print(method, unit, got)
print("keys", len(d.KEYS), d.KEYS)
for key in d.KEYS[:8]:
    for unit in ("°F", "W", "Wh", "l/min"):
        print(key, unit, [d.said(lambda p, v, m=m: d.reading(p, v, unit, key, m), d.P["after"], "21.5")
                          for m in ("read", "read_power_kw", "read_flow_kg_s")])
try:
    d.ROWS["dhw_planner._dhw_window_floors, the p90"](d.P["after"], 3.0)
except Exception:
    traceback.print_exc()
