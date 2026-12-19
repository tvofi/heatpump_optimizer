"""Lens-2 harness for D17-k1-A1 (own metric).

Doc promise: docs/configuration.md:1243 -- with 'Price the supply temperature lift' on, the
supply temperature priced is "the model's own weather curve"; docs/configuration.md:1362 --
in one zone the model uses the house 'Heat loss coefficient' (two-zone uses each zone's own).
docs/configuration.md:250: heat loss sets demand (0.25 kW/C x 20 C = 5 kW).
Oracle (from the doc, not the code): on a one-zone direct plant a 4x higher heat loss means
4x the demand, so the model's weather curve (the supply needed to deliver it) must be
hotter, and the space COP the plan prices at -15 C must be lower (lift charged above 35 C).
Metrics, all on the coordinator's own ThermalModel built from a plain one-zone entry:
  demand_ratio  = coordinator._space_demand_kw at HL 0.6 / at HL 0.15 (control: the model reads HL)
  curve_delta   = coord._thermal_model.curve_flow_temp(-15) at HL 0.6 minus at HL 0.15 (K)
  cop_delta     = coord._thermal_model.compute_cop(-15) HL0.6 minus HL0.15 (priced COP)
  cop_flag_delta_hl060 = compute_cop(-15) flow_curve on minus off at HL 0.6
Two-zone control: the same with two_zone on and each zone loss raised, curve must move.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from heatpump_optimizer import const as c
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator


def build(extra):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("20.0"))
    hass.states.set("sensor.outdoor", FakeState("-15.0"))
    cfg = {c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    cfg.update(extra)
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(co._update_current_state())
    return co


r = {}
for hl in (0.15, 0.6):
    for flag in (True, False):
        co = build({c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: hl, c.CONF_FLOW_CURVE_COP_ENABLED: flag})
        m = co._thermal_model
        assert not co._thermal_params.two_zone_enabled
        assert co._thermal_params.heat_loss_coefficient == hl, co._thermal_params.heat_loss_coefficient
        r[(hl, flag)] = (co._space_demand_kw(), m.curve_flow_temp(-15.0), m.compute_cop(-15.0))
print(f"RESULT demand_hl015={r[(0.15,True)][0]:.2f} kW demand_hl060={r[(0.6,True)][0]:.2f} kW")
print(f"RESULT demand_ratio={r[(0.6,True)][0]/r[(0.15,True)][0]:.2f}")
print(f"RESULT curve_hl015={r[(0.15,True)][1]:.2f} C curve_hl060={r[(0.6,True)][1]:.2f} C")
print(f"RESULT curve_delta={r[(0.6,True)][1]-r[(0.15,True)][1]:.2f} K")
print(f"RESULT cop_hl015={r[(0.15,True)][2]:.3f} cop_hl060={r[(0.6,True)][2]:.3f} cop_delta={r[(0.6,True)][2]-r[(0.15,True)][2]:.3f}")
print(f"RESULT cop_flag_delta_hl060={r[(0.6,True)][2]-r[(0.6,False)][2]:.3f}")
# Two-zone control: raise both zone losses x4
z = {}
for k in (1, 4):
    co = build({c.CONF_TWO_ZONE_MODE: "on", c.CONF_FLOW_CURVE_COP_ENABLED: True,
                c.CONF_UPPER_FLOOR_HEAT_LOSS: 0.08 * k, c.CONF_LOWER_FLOOR_HEAT_LOSS: 0.07 * k})
    z[k] = (co._thermal_params.two_zone_enabled, co._thermal_model.curve_flow_temp(-15.0))
print(f"RESULT twozone_enabled={int(z[4][0])} twozone_curve_delta={z[4][1]-z[1][1]:.2f} K (control)")
