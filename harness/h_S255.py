"""S255: two zone groups, 22 and 18 C, behind a valve, a mild day: the warm group needs heat at its target beside the cool one,
yet free-running both stand above target. At every tank level that draws nothing, demand and made are both exactly 0."""
from hx import *
from custom_components.heatpump_optimizer.zone_groups import ZoneGroupSpec, serialize_zone_groups
def spec(g, other, day):
    return ZoneGroupSpec(g, g, thermal_mass_kwh_per_k=3.0, adjacency=((other, 0.2),), comfort_day_c=day, comfort_night_c=day, comfort_min_c=day - 2.0)
stored = serialize_zone_groups([spec("living", "bed", 22.0), spec("bed", "living", 18.0)])
o = opt_of(house(dhw=False, mixing_valve_mode="smart_read", buffer_tank_volume=500.0, zone_groups=stored))
for out in (19.5, 21.0):
    s = ThermalState(room_temperature=22.0, slab_temperature=22.0, upper_floor_temperature=22.0, lower_floor_temperature=22.0,
                     buffer_tank_temperature=30.0, outdoor_temperature=out)
    temps = np.r_[np.full(8, out), np.linspace(out, 2.0, 16)]
    w = om.WeatherSeries(outdoor_temps=temps, wind_speeds=np.zeros(24), precipitation=np.zeros(24), solar_radiation=np.zeros(24))
    h = om._thermostat_held_state(o.model, s, w, o.target, 0.5)
    print("held tank %.3f zones %s" % (h.buffer_tank_temperature, np.round(h.zone_temperatures, 3).tolist() if h.zone_temperatures is not None else None))
    show("out=%g" % out, o.optimize(inputs=inputs(s, 24, temps, 1.5)))
