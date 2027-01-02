"""Zones nothing reads, one heated and one not: what the first cycle after a start publishes, and where the model itself has them."""
import sys
import numpy as np
from lib import *
from heatpump_optimizer.zone_groups import zone_arrays, zone_temperatures
from heatpump_optimizer import zone_physics
A = za.ZoneAnswer
ans = (A("Ground floor", (), "slab", 60.0), A("Bedrooms", (), "direct", 40.0), A("Cellar", (), "none", 30.0))
for outdoor in ("-2.0", "-15.0", "10.0"):
    now = datetime.now(timezone.utc)
    coord, entry = house(ans, {}, states={"sensor.outdoor": FakeState(outdoor, last_updated=now - timedelta(minutes=3))})
    cycle(coord)
    rows = coord.data.get("zones")
    print("outdoor", outdoor, "house reading 21.25")
    if rows:
        show(rows, "label", "temperature", "measured", "heated")
    res = coord._optimization_result
    for gid, air in (res.zone_temps or {}).items():
        print("    plan of", gid, [round(float(v), 1) for v in air[::8]], "last", round(float(air[-1]), 1))
    p, state, model = coord._ctx._thermal_params, coord._ctx._current_state, coord._thermal_model
    z = zone_arrays(p.zones)
    air, slab = zone_temperatures(p, state)
    loss = zone_physics.zone_loss(model, [0.0], [0.0])[0] if hasattr(zone_physics, "zone_loss") else None
    for k, g in enumerate(p.zone_groups):
        pull = loss[k] * float(outdoor) + z.conductance[k] @ air + z.k_slab[k] * slab[k]
        free = z.area_share[k] * model.internal_gains_at(3.0)
        rest = float((pull + free) / (loss[k] + z.conductance[k].sum() + z.k_slab[k]))
        print("    at rest without the pump's heat:", g.label, round(rest, 1), "| conductance to the others", round(float(z.conductance[k].sum()), 4), "loss", round(float(loss[k]), 4))
