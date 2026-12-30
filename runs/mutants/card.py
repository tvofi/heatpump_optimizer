from heatpump_optimizer.thermal_model import ThermalParameters as T
T.legionella_cycle_active = property(lambda s: s.dhw_legionella_enabled)
