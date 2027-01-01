import logging,sys,warnings
logging.basicConfig(level=logging.WARNING,stream=sys.stdout,format="%(levelname)s %(name)s %(message)s"); logging.captureWarnings(True)
from custom_components.heatpump_optimizer import fabric_learning as f, thermal_model as tm, zone_groups as zg
g=[zg.ZoneGroupSpec(k,k,thermal_mass_kwh_per_k=4.0,sensor_entity="sensor."+k) for k in "ab"]
p=tm.ThermalParameters(zone_groups=tuple(g),mixing_valve_mode="manual",buffer_tank_volume=750.0)
s=tm.ThermalState(zone_temperatures=(21.0,19.0))
print(p.nzone_active,f.learned_zone_temperature(s,p,(True,False)),f.learned_zone_temperature(s,p,(False,False)),f.learned_zone_temperature(s,p,(False,False),by_loss=True))
