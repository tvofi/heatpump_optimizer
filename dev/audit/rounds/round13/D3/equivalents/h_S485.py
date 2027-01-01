"""A hot water minimum of 46.1 C saved by the set_thermal_parameters service, the tank reading 46.1 C,
a live cold-water sensor at 9.2 C, a separate tank (effectiveness 1.0, the default)."""
import asyncio
import plants
from heatpump_optimizer import coordinator as cm, services
from heatpump_optimizer.thermal_model import store_short_of_tap
from datetime import datetime, timezone
from dataclasses import replace
def run(mn, inlet, tank):
    hass, entry, c = plants._r9f13_make("s485", {"dhw_temp_entity": "sensor.dhw"})
    async def noop(*a, **k): return None
    c.async_request_refresh = noop
    c._floor_rails = lambda now, listed=(): []   # rooms warm: only the tank rail is under test
    data = services.SERVICE_SCHEMA_SET_THERMAL_PARAMS({"dhw_min_temperature": mn})
    asyncio.run(c.async_update_thermal_params(data))
    cm._publish_params(c, dhw_enabled=True, dhw_inlet_current=inlet)
    ctx = cm._ctx_of(c); st = replace(ctx._current_state, dhw_temperature=tank)
    c._ctx = replace(ctx, _current_state=st)
    c._outage_dhw_until = datetime(2999, 1, 1, tzinfo=timezone.utc)
    p = cm._ctx_of(c)._thermal_params
    print(f"min {p.dhw_min_temp} inlet {inlet} tank {tank}: floor in the tank {p.dhw_store.store_temp_for_tap(p.dhw_min_temp)!r}",
          "| tank called too cold:", store_short_of_tap(p, tank),
          "| peak guard refused:", c._guard_floor_hold(),
          "| outage queue holds hot water:", c._outage_dhw_hold(datetime.now(timezone.utc)))
run(46.1, 9.2, 46.1); run(45.1, 10.2, 45.1); run(46, 9.2, 46.0)
