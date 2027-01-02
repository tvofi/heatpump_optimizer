"""Does a whole-house mass or loss set by the action reach the plan's physics in a house of zones? The zones the solver reads, and a day at the same power, before and after the call."""
from lib import *
import dataclasses
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries
import numpy as np
from heatpump_optimizer import services as sv, zone_solver as zs
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import ServiceValidationError
A = za.ZoneAnswer
GROUPS = (A("Ground floor", ("sensor.g",), "slab", 60.0), A("Bedrooms", ("sensor.b",), "direct", 40.0, day_c=19.0), A("Cellar", (), "none", 30.0, day_c=12.0))
ROOMS = {"sensor.g": 21.2, "sensor.b": 18.9}
class Call:
    def __init__(self, data): self.data = data
async def no_refresh(): return None
def after(answers, fields):
    """What a house made of the stored options reads, after the real handler behind the action's own schema."""
    c, e = house(answers, ROOMS if answers else None, indoor=20.4)
    c.async_request_refresh = no_refresh; e.runtime_data = c; e.state = ConfigEntryState.LOADED; c.hass.config_entries.entries.append(e)
    said = "no call"
    if fields:
        try: asyncio.run(sv.handle_set_thermal_params(c.hass, Call(dict(sv.SERVICE_SCHEMA_SET_THERMAL_PARAMS(dict(fields)))))); said = "accepted, stored " + str({k: e.options.get(k) for k in fields})
        except ServiceValidationError as err: return "refused: " + str(err)[:90], None, None
    c2 = Coord(c.hass, FakeEntry(data=dict(e.data), options=dict(e.options))); light(c2)
    p = c2._ctx._thermal_params; n = 96
    out = ThermalModel(p).simulate_trajectory(c2._current_state, np.full(n, 1.5), WeatherSeries(outdoor_temps=np.full(n, -5.0)))
    return said, [tuple(round(x, 5) if isinstance(x, float) else x for x in dataclasses.astuple(z)) if dataclasses.is_dataclass(z) else z for z in zs.zone_table(p)], out
def arrays(out):
    found = []
    def walk(x):
        if isinstance(x, np.ndarray) and x.dtype.kind == "f": found.append(x)
        elif isinstance(x, dict): [walk(v) for v in x.values()]
        elif isinstance(x, (list, tuple)): [walk(v) for v in x]
        elif dataclasses.is_dataclass(x): [walk(getattr(x, f.name)) for f in dataclasses.fields(x)]
    walk(out); return found
for name, answers in (("three zones", GROUPS), ("one zone", GROUPS[:1]), ("no zones (control: the fields act)", ())):
    print("==", name); _, table0, out0 = after(answers, None)
    for fields in ({"house_thermal_mass": 40.0}, {"house_heat_loss_coefficient": 0.45}):
        said, table, out = after(answers, fields)
        a, b = arrays(out0), arrays(out) if out is not None else []
        print("  ", fields, "->", said, "| the solver's zones", "the same" if table == table0 else "changed",
              "| a day at 1.5 kW: largest change", max((float(np.max(np.abs(x - y))) for x, y in zip(a, b) if x.shape == y.shape), default=None), "over", len(a), "series")
