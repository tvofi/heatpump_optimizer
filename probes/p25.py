"""The very first payload after Home Assistant starts, before the first solve: what the zone rows say, and how many readings they had."""
from lib import *
A = za.ZoneAnswer
from heatpump_optimizer import coordinator as cm
real = rooms.zones_published
calls = []
def noted(params, state, config, now, seen, report):
    calls.append((len(params.zone_groups), len(seen))); return real(params, state, config, now, seen, report)
for mod in list(sys.modules.values()):
    if getattr(mod, "zones_published", None) is real: mod.zones_published = noted
GROUPS = (A("Ground floor", ("sensor.g",), "slab", 60.0), A("Bedrooms", ("sensor.b",), "direct", 40.0, day_c=19.0), A("Cellar", (), "none", 30.0, day_c=12.0))
c0, e0 = house(GROUPS, {"sensor.g": 21.2, "sensor.b": 18.9}, indoor=20.4)
def start(**how):
    c = Coord(c0.hass, FakeEntry(data=dict(e0.data)), **how)
    c._fetch_tibber_prices, c._prices = c0._fetch_tibber_prices, c0._prices
    return c
def tell(tag, c, d):
    rows = (d or {}).get("zones") or []
    print(f"{tag}: {len(rows)} rows, readings had {calls[-1:] or '-'}; house {(d or {}).get('indoor_temp')} first solve pending {(d or {}).get('first_solve_pending', (d or {}).get('first_solve'))}")
    show(rows, "label", "temperature", "measured", "age_minutes", "target_c")
print("== built before any cycle (a service call right after the start)")
c = start(); calls.clear()
try: tell("  ", c, c._build_data_dict())
except Exception as e: print("   raises", type(e).__name__, e)
print("== the first update with the first solve put off (Home Assistant's start)")
c = start(skip_first_solve=True); calls.clear()
d = asyncio.run(c._async_update_data()); tell("  ", c, d)
print("== the update after it")
c.data = d; calls.clear(); d = asyncio.run(c._async_update_data()); tell("  ", c, d)
c.data = d; tell("   built again", c, c._build_data_dict())
