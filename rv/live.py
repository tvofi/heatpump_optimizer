"""Reviewer: the live house of #5067 (upper .667, lower .667 nameplate; first figures .110 and .363): what the new start gives it before a sample."""
import os,sys
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters
p=ThermalParameters(mixing_valve_mode="manual",two_zone_enabled=True,upper_floor_emitter="radiators",lower_floor_emitter="floor")
p=replace(p,max_electrical_power=p.max_electrical_power*(1.333/sum(E.emitter_ends(p)[0])),radiator_power_fraction=.5)
a=E.emitter_ends(p)[1]; p=replace(p,upper_floor_heat_loss=p.upper_floor_heat_loss*.110/a[0],lower_floor_heat_loss=p.upper_floor_heat_loss*.110/a[0])
print("nameplate",[round(x,3) for x in E.emitter_ends(p)[0]],"first",[round(x,3) for x in E.emitter_ends(p)[1]],"in use",[round(c.ua,3) for c in E.emitter_circuits(p)],"flow 0 C",round(float(ThermalModel(p).flow_target_for_indoor(21.,0.)),1))
