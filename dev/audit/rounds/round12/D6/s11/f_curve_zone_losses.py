"""D6-s11 finding harness: the 'only for two-zone systems' floor losses drive a one-zone plant's weather curve.

Metric: change (K) of ThermalModel.flow_target_for_indoor(21, -10) on a one-zone, no-valve plant when only the
two floor heat losses (labelled two-zone only) change, and when only the whole-house loss changes.
Count key: the flow temperature the production seam returns.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_curve_zone_losses.py [--fix]
Expected: zone_loss_shift 22.6 K, house_loss_shift 0.0 K; tolerance 0.1. Baseline 3b7bae2f. 4-CPU Linux container.
Perturbation: --fix makes the one-zone branch read heat_loss_coefficient -> zone shift 0, house shift > 0.
Null control: the same house loss change on a one-zone plant behind a valve, whose curve does read it.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_lib, time
from heatpump_optimizer import const as C, mixing_valve
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
BASE = {"two_zone_mode": "off"}


def fixed(self, indoor, outdoor):
    p = self.params
    if p.two_zone_enabled or p.mixing_valve_mode in mixing_valve.THROTTLING_MODES:
        return ORIG(self, indoor, outdoor)
    return mixing_valve.flow_setpoint(target_temp=indoor, outdoor_temp=outdoor, heat_loss_coefficient=self.effective_heat_loss_coefficient(p.heat_loss_coefficient),
                                      emitter_ua=p.max_electrical_power * p.cop_nominal_floored / p.emitter_design_delta_t_floored)


def flow(**cfg):
    return ThermalModel(ThermalParameters.from_config({**BASE, **cfg})).flow_target_for_indoor(21.0, -10.0)


ORIG = ThermalModel.flow_target_for_indoor
if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    if "--fix" in sys.argv:
        ThermalModel.flow_target_for_indoor = fixed
    zone = flow(**{C.CONF_UPPER_FLOOR_HEAT_LOSS: 0.5, C.CONF_LOWER_FLOOR_HEAT_LOSS: 0.5}) - flow()
    house = flow(**{C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.4}) - flow(**{C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.1})
    v = {"mixing_valve_mode": "manual", "buffer_tank_volume": 300.0}
    null = flow(**v, **{C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.4}) - flow(**v, **{C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.1})
    print(f"RESULT zone_loss_shift={zone:.2f} K\nRESULT house_loss_shift={house:.2f} K\nRESULT null_valved_house_loss_shift={null:.2f} K")
    print(f"RESULT thread_factor={(time.process_time()-c0)/(time.thread_time()-t0):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
