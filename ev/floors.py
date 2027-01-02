"""The floor each rail holds a zone to: main against the join.  Run from a tree's root."""
import sys
from datetime import datetime, timezone
sys.path[:0] = ["tests/hastub", "custom_components"]
from heatpump_optimizer import away, zone_solver as zs
from heatpump_optimizer.optimizer import OptimizationConfig

def rows(**house):
    for own in (None, 15.0, 17.0, 21.0, 23.0):
        base = OptimizationConfig(**house)
        z = zs.ZoneComfort("first", (), day_c=own, night_c=None, from_house=True)
        if False:
            z = zs.with_house_band(base, z)
        o = OptimizationConfig(**house, zones=(z, zs.ZoneComfort("rest")))
        f = away.delivered_floors_c(o, None, datetime(2027, 1, 14, 12, tzinfo=timezone.utc), frozenset(), 2.0, lambda s: None)
        print("house floor", base.min_temp, "target", base.target_temp, "| own target", own, "min_c", z.min_c, "-> floors", tuple(round(x, 2) for x in f))

rows(min_temp=19.0, max_temp=23.0, target_temp=21.0)
rows(min_temp=20.0, max_temp=23.0, target_temp=21.0)
