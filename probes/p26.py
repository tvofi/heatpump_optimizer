"""The action set_thermal_parameters on a house of zone groups: what is stored, what the plan makes of it, and which entities a zone has of its own."""
import datetime as _real
T0 = _real.datetime(2027, 1, 15, 20, 7, tzinfo=_real.timezone.utc)
class _Meta(type):
    def __instancecheck__(cls, x): return isinstance(x, _real.datetime)
    def __subclasscheck__(cls, c): return issubclass(c, _real.datetime)
class Still(_real.datetime, metaclass=_Meta):
    @classmethod
    def now(cls, tz=None): return T0.astimezone(tz) if tz else T0.replace(tzinfo=None)
    @classmethod
    def utcnow(cls): return T0.replace(tzinfo=None)
import lib
from lib import *
from homeassistant.util import dt as dt_util
import numpy as np
from heatpump_optimizer import services as sv
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import ServiceValidationError
from harness import ha_setup_entry  # noqa: F401
for name, mod in list(sys.modules.items()):
    if name.startswith("heatpump_optimizer") or name == "lib":
        for attr in ("datetime", "_dt"):
            if getattr(mod, attr, None) is _real.datetime: setattr(mod, attr, Still)
dt_util.freeze(T0)
A = za.ZoneAnswer
GROUPS = (A("Ground floor", ("sensor.g",), "slab", 60.0), A("Bedrooms", ("sensor.b",), "direct", 40.0, day_c=19.0), A("Cellar", (), "none", 30.0, day_c=12.0))
ROOMS = {"sensor.g": 21.2, "sensor.b": 18.9}
class Call:
    def __init__(self, data): self.data = data
async def no_refresh(): return None
def ask(answers, fields, extra=None):
    """The real handler behind the action's own schema, then a plan by a coordinator built from what it stored."""
    c, e = house(answers, ROOMS if answers else None, indoor=20.4, extra=extra)
    c.async_request_refresh = no_refresh; e.runtime_data = c; e.state = ConfigEntryState.LOADED; c.hass.config_entries.entries.append(e)
    try:
        asyncio.run(sv.handle_set_thermal_params(c.hass, Call(dict(sv.SERVICE_SCHEMA_SET_THERMAL_PARAMS(dict(fields))))))
    except ServiceValidationError as err:
        return "refused: " + str(err)[:110], None
    stored = {k: e.options.get(k) for k in fields}
    c2 = Coord(c.hass, FakeEntry(data=dict(e.data), options=dict(e.options)))
    c2._fetch_tibber_prices, c2._prices = c._fetch_tibber_prices, c._prices
    cycle(c2); r = c2._optimization_result
    return f"accepted, stored {stored}", (np.round(np.asarray(r.power_schedule, float), 6), {k: np.round(np.asarray(v, float), 4) for k, v in (r.zone_temps or {}).items()})
def same(a, b):
    if a is None or b is None: return "-"
    d = float(np.max(np.abs(a[0] - b[0]))); z = max((float(np.max(np.abs(a[1][k] - b[1][k]))) for k in a[1]), default=0.0)
    return f"power differs by at most {d:.4f} kW over the plan, zones by {z:.4f} K"
for name, answers, extra in (("three zones", GROUPS, None), ("one zone", GROUPS[:1], None), ("no zones, one-zone house", (), None),
                             ("no zones, two floors", (), {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "lower_floor_temp_entity": "sensor.g"})):
    print("==", name)
    said0, plan0 = ask(answers, {"dhw_cooling_rate": 0.3}, extra)
    print("   (null control, the same call twice:", same(plan0, ask(answers, {"dhw_cooling_rate": 0.3}, extra)[1]) + ")")
    for fields in ({"house_thermal_mass": 40.0}, {"house_heat_loss_coefficient": 0.45}, {"upper_floor_thermal_mass": 40.0}):
        try: said, plan = ask(answers, fields, extra)
        except Exception as err: said, plan = f"{type(err).__name__}: {str(err)[:120]}", None
        print("  ", fields, "->", said, "|", same(plan0, plan))
c, e = house(GROUPS, ROOMS, indoor=20.4); cycle(c)
made_ = []
for cls in vars(sn).values():
    if isinstance(cls, type) and issubclass(cls, sn.HeatPumpOptimizerSensorBase) and cls.__module__ == sn.__name__:
        try: made_.append(cls(c, e))
        except Exception: pass
ids = {g.group_id for g in c._ctx._thermal_params.zone_groups}
print("== entities named after a zone:", [s.unique_id for s in made_ if any(i in str(getattr(s, "unique_id", "")) for i in ids)], "of", len(made_), "| zones", sorted(ids))
for s in made_:
    if type(s).__name__ in ("UpperFloorTempSensor", "LowerFloorTempSensor", "IndoorTempSensor", "RoomAverageTempSensor"):
        print("  ", type(s).__name__, "state", s.native_value, "available", s.available, "on by default", getattr(s, "entity_registry_enabled_default", getattr(s, "_attr_entity_registry_enabled_default", True)))
