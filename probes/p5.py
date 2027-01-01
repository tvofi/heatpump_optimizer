"""What the card's Save sends for every zone, through the service's own schema (nzone-publish)."""
from lib import *
import voluptuous as vol
from heatpump_optimizer import services as sv, topology as tp
sent = json.load(open(sys.argv[1]))
for k, data in sent.items():
    if not data: print(k, "nothing sent"); continue
    try:
        got = sv.SERVICE_SCHEMA_APPLY_TOPOLOGY(data)
        print(k, "zones: accepted", len(got["positions"]), "places;", "same" if got["positions"] == data["positions"] else "changed")
    except vol.Invalid as err:
        print(k, "zones: REFUSED", err)
bad = ["zone_", "zone_A", "zone_a b", "zone_" + "a" * 33, "zone_a\n", "Zone_a", "zone_é", "zone_-a", "nowhere"]
for p in bad:
    try:
        sv.SERVICE_SCHEMA_APPLY_TOPOLOGY({"layout": "no_valve", "positions": {p: [1, 2]}}); print("   admitted:", repr(p))
    except vol.Invalid as err:
        print("   refused:", repr(p), str(err)[:90])
for v in ([1], [1, 2, 3], ["x", 1], [float("nan"), 1], [float("inf"), 1], [1e9, -5]):
    try:
        print("   value", v, "->", sv.SERVICE_SCHEMA_APPLY_TOPOLOGY({"positions": {"zone_a": v}})["positions"])
    except vol.Invalid as err:
        print("   value", v, "refused", str(err)[:80])
