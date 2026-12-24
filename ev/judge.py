import json, sys
sys.path[:0] = ["tests/hastub", "custom_components", "."]
from heatpump_optimizer import services as s
S = {"simulate_plan": s.SERVICE_SCHEMA_SIMULATE_PLAN, "apply_schedule": s.SERVICE_SCHEMA_APPLY_SCHEDULE}
for c in json.load(open(sys.argv[1])):
    try: S[c["service"]](c["data"]); r = "accepted"
    except Exception as e: r = f"REFUSED {e}"
    d = c["data"]; print(c["name"], "|", c["service"], "|", {k: d.get(k) for k in ("silent_mode_power_fraction", "comfort_temp_day", "day_end_hour")}, "->", r)
