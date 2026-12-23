"""Metric: percent change of the planned hot-water COP (ThermalModel.marginal_cop, channel "dhw") caused by assigning only the
supply temperature sensor, with "price the supply temperature lift" (flow_curve_cop_enabled) off. The German text says 0.
Hooks thermal_model:ThermalModel.marginal_cop. Expected: -14 % or so per cell, exact.
Perturbation: --no-prior sets flow_lift.CHARGE_OFFSET_COIL_PRIOR_K and CHARGE_OFFSET_SPACE_PRIOR_K to 0 -> 0 cells move.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12/D6/s6/supply_sensor_effect.py [--no-prior]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E
K, TM, FL = E.K, E.M("thermal_model"), E.M("flow_lift")
if "--no-prior" in sys.argv:
    FL.CHARGE_OFFSET_COIL_PRIOR_K = FL.CHARGE_OFFSET_SPACE_PRIOR_K = 0.0
BASE = {K.CONF_DHW_ENABLED: True}
def model(extra): return TM.ThermalModel(TM.ThermalParameters.from_config({**BASE, **extra}))
off, on = model({}), model({K.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply"})
assert not on.params.flow_curve_cop
moved, out = 0, []
for outdoor in (-15.0, -5.0, 0.0, 7.0, 15.0):
    for tank in (35.0, 50.0):
        a, b = (float(m.marginal_cop(outdoor, "dhw", tank)) for m in (off, on))
        d = 100 * (b / a - 1); out.append(d); moved += abs(d) > 1e-9
        print(f"outdoor={outdoor} tank={tank} cop_without={a:.3f} cop_with={b:.3f} change={d:.1f}%")
print(f"RESULT cells_moved={moved} of {len(out)} count")
print(f"RESULT cop_change_min={min(out):.2f} percent"); print(f"RESULT cop_change_max={max(out):.2f} percent")
