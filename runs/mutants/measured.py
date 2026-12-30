from heatpump_optimizer.thermal_model import ThermalModel as M
o = M.simulate_step
M.simulate_step = lambda self, *a, measured_heat_kw=None, **k: o(self, *a, **k)
