from heatpump_optimizer.thermal_model import ThermalParameters
for e in (1.0,0.85,0.75):
    p=ThermalParameters(dhw_enabled=True,dhw_tank_volume=300.,buffer_tank_volume=300.,buffer_max_temp=60.,one_store=True,dhw_effectiveness=e,dhw_setpoint=45.,dhw_min_temp=40.)
    print("coil",e,"user's number",p.dhw_setpoint,"tank held at",round(p.dhw_tank_setpoint,2))
