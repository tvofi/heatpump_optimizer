import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
from heatpump_optimizer import inputs as i
from heatpump_optimizer import external_heat as eh

def reader(value, unit):
    hass = FakeHass({"sensor.x": FakeState(value, unit=unit, last_updated=T0)})
    return i.InputReader(hass, {co.CONF_POWER_ENTITY: "sensor.x", "k": "sensor.x"}, now=lambda: T0)

def out(r):
    return (r.value, r.problem)

for label, unit_p, unit_t, unit_f, unit_c in (("big-factor units", "MW", "MWh", "m³/s", "SEK/Wh"), ("ordinary units", "W", "°F", "L/min", "öre/kWh")):
    for value in ("inf", "1e306", "1500", "-3"):
        tag = f"{label} {value}"
        show(f"{tag} read_power_kw[{unit_p}]", tried(lambda: out(reader(value, unit_p).read_power_kw(co.CONF_POWER_ENTITY))))
        show(f"{tag} read_flow[{unit_f}]", tried(lambda: out(reader(value, unit_f).read_flow_kg_s("k"))))
        show(f"{tag} read[{unit_t}]", tried(lambda: out(reader(value, unit_t).read("k"))))
        show(f"{tag} price_per_kwh[{unit_c}]", tried(lambda: i.price_per_kwh(value, unit_c)))
        show(f"{tag} state_power_kw[{unit_p}]", tried(lambda: i.state_power_kw(FakeState(value, unit=unit_p))))
        show(f"{tag} external_heat flue reads[{unit_p}]", tried(lambda: eh.reading_of(float(value), unit_p)))
