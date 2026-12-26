"""setpoint_check.py: what the user asks, what the tank is held at, the ready cap and the cycle, on the verdict's cases N2 to N4."""
import dataclasses, sys
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from heatpump_optimizer import thermal_model as TM
B = dict(dhw_enabled=True, dhw_tank_volume=300., buffer_tank_volume=300., buffer_max_temp=60.)
for name, k in {
    "ordinary tank 45/40": {"dhw_setpoint": 45., "dhw_min_temp": 40.},
    "coil 0.85, 45/40": {"one_store": True, "dhw_effectiveness": .85, "dhw_setpoint": 45., "dhw_min_temp": 40.},
    "station 0.75, 45/40": {"one_store": True, "dhw_effectiveness": .75, "dhw_setpoint": 45., "dhw_min_temp": 40.},
    "coil 0.85, 55/50, disinfection 60, store max 70": {"one_store": True, "dhw_effectiveness": .85, "dhw_setpoint": 55., "dhw_min_temp": 50., "dhw_legionella_enabled": True, "dhw_legionella_temp": 60., "buffer_max_temp": 70., "dhw_combi_legionella_force": True},
    "effectiveness 1.0, 65 asked, pump limit 55": {"one_store": True, "dhw_effectiveness": 1., "dhw_setpoint": 65., "dhw_min_temp": 45., "pump_max_outlet_c": 55.},
}.items():
    names = {f.name for f in dataclasses.fields(TM.ThermalParameters)}
    p = TM.ThermalParameters(**{a: b for a, b in {**B, **k}.items() if a in names})
    c = p.dhw_cycle_temp
    print("%-50s asked %.1f tank %.1f everyday cap %.1f cycle %s hard cap %.1f" % (name, p.dhw_setpoint, p.dhw_tank_setpoint, p.dhw_max_temp, None if c is None else round(c, 1), p.dhw_hard_max_temp), "| cycle at or over the everyday tank", c is None or c >= p.dhw_tank_setpoint)
