"""V2 own harness for D2-k1-2 (apply_dhw_coil fabricates heat when the wood clamp fires).

Metric (own): per coil call, fabricated_kWh = heat removed from the DHW tank's
debit by the coil, (draw_in - draw_out) * dhw_draw_scale(T_dhw, inlet) * dt,
minus the heat the wood tank actually gave up, C_wood * (wood_before - wood_after).
Summed over a 24 h zero-pump walk of ThermalModel.simulate_trajectory_with_dhw
on the golden wood_coil spec (observational wrap only, production untouched).
Also: published DHW end temperature, and the DHW end temperature of the same
walk where the coil's credit is limited to what the wood tank gave up
(computed by re-running with the extra draw restored -- a counterfactual arm).

Run from WT: PYTHONPATH=tests/hastub python3 SCR/own/D2-k1-2.py
"""
import os
import sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

ORIG = tm.ThermalModel.apply_dhw_coil
LEDGER = []


def observed(self, state, draw_kw, dhw_temp, dt_hours):
    wood0 = state.wood_tank_temperature
    out = ORIG(self, state, draw_kw, dhw_temp, dt_hours)
    if wood0 is not None:
        scale = tm.dhw_draw_scale(dhw_temp, self.params.dhw_inlet_reference)
        credit = (draw_kw - out) * scale * dt_hours
        gave = self.params.wood_tank_thermal_mass * (wood0 - state.wood_tank_temperature)
        LEDGER.append(credit - gave)
    return out


def honest(self, state, draw_kw, dhw_temp, dt_hours):
    """Counterfactual: same production call, then the unbacked credit returned to the draw."""
    wood0 = state.wood_tank_temperature
    out = ORIG(self, state, draw_kw, dhw_temp, dt_hours)
    if wood0 is not None:
        scale = tm.dhw_draw_scale(dhw_temp, self.params.dhw_inlet_reference)
        credit = (draw_kw - out) * scale * dt_hours
        gave = self.params.wood_tank_thermal_mass * (wood0 - state.wood_tank_temperature)
        if scale > 0 and credit - gave > 0:
            out += (credit - gave) / (scale * dt_hours)
    return out


def walk(vol, litres, window, wrap):
    spec = dict(golden.SCENARIOS["wood_coil"])
    co = dict(spec["config_overrides"], wood_tank_volume=vol)
    if litres is not None:
        co.update(dhw_daily_consumption=litres, dhw_windows=window)
    spec["config_overrides"] = co
    b = golden.make(**spec)
    m = b["optimizer"].model
    assert m.params.dhw_coil_active
    n = 96
    w = tm.WeatherSeries(outdoor_temps=np.asarray(b["outdoor"])[:n])
    tm.ThermalModel.apply_dhw_coil = wrap
    LEDGER.clear()
    try:
        out = m.simulate_trajectory_with_dhw(
            b["state"], np.zeros(n), np.zeros(n), w, step_hours=np.arange(n) * 0.25, dt_hours=0.25)
    finally:
        tm.ThermalModel.apply_dhw_coil = ORIG
    return out[4], out[6], list(LEDGER)


for vol, litres, window, tag in ((50.0, None, None, "base_default"),
                                 (50.0, 500.0, "06:00-06:30", "pert_500"),
                                 (50.0, 1000.0, "06:00-07:00", "pert_1000"),
                                 (500.0, 1000.0, "06:00-07:00", "null_V500_1000")):
    dhw, wood, led = walk(vol, litres, window, observed)
    dhw_h, wood_h, _ = walk(vol, litres, window, honest)
    fab = sum(x for x in led if x > 1e-12)
    print(f"RESULT own[{tag}] V={vol:g} fabricated_kwh={fab:.4e} steps_fab={sum(1 for x in led if x > 1e-12)} "
          f"min_wood={wood.min():.3f} max_dhw_overstatement={np.max(dhw - dhw_h):.4f}K end_dhw={dhw[-1]:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
