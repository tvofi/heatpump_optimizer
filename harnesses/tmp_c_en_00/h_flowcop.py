"""ThermalModel.compute_cop at -10 °C outdoor with flow_curve_cop_enabled off/on (no valve), and with
a throttling valve (option refused). Run from tree root: PYTHONPATH=tests/hastub python3 h_flowcop.py"""
import sys; sys.path.insert(0,'.')
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel
for cfg in ({}, {"flow_curve_cop_enabled": True}, {"flow_curve_cop_enabled": True, "mixing_valve_mode": "manual"}):
    p=ThermalParameters.from_config(cfg); m=ThermalModel(p)
    print(cfg, 'flow_curve_cop', p.flow_curve_cop, 'curve_flow(-10)', m.curve_flow_temp(-10.0) if p.flow_curve_cop else None, 'cop(-10)', round(float(m.compute_cop(-10.0)),3))
for bias in (0.0, 20.0):
    for on in (False, True):
        p=ThermalParameters.from_config({"flow_curve_cop_enabled": on}); p.flow_curve_bias=bias; m=ThermalModel(p)
        print('bias',bias,'option',on,'cop(-10)',round(float(m.compute_cop(-10.0)),3))
