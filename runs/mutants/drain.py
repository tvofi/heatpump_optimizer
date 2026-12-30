from heatpump_optimizer.thermal_model import ThermalParameters as T
o = T.dhw_tank_setpoint
T.dhw_tank_setpoint = property(lambda s: o.fget(s) + (2. if s.mixing_valve_target > 25. else 0.))
