"""D2-s2-74 perturbation: _max_pump_rise answers with the marginal_cop ceiling, then the unchanged harness runs."""
import runpy, sys
g = runpy.run_path("dev/audit/rounds/round13/D2/s2-twin/d2_s2_74_max_pump_rise_lift.py", run_name="d2s274")
C = g["HeatPumpOptimizerCoordinator"]
def lifted(self, tank):
    p, m = self._thermal_params, self._thermal_model
    s = self._current_state
    temp = s.dhw_temperature if tank == "dhw" else s.buffer_tank_temperature
    cap = p.dhw_store.capacity_kwh_per_c if tank == "dhw" else p.buffer_tank_thermal_mass
    return float(g["delivered_heat_kw"](p, max(m.marginal_cop(7.0, tank, temp), 1.0), p.max_electrical_power)) / cap
C._max_pump_rise = lifted
g["main"]()
