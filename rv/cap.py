"""Reviewer: where the flow the plan writes to the valve FALLS on updating: no samples, flow written, grid of houses."""
import os,sys,itertools
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters
M=sorted(mixing_valve.THROTTLING_MODES)[0]; R,F=E.EMITTER_RADIATORS,E.EMITTER_FLOOR
for z,kw,l,s,o in itertools.product(("1F","1R","RF","FF"),(1.5,3.,5.),(.10,.20,.30),(.6,1.,1.5),(-20.,-10.,0.)):
  p=replace(ThermalParameters(),mixing_valve_mode=M,valve_flow_written=True,max_electrical_power=kw,heat_loss_coefficient=l,upper_floor_heat_loss=l*.5,lower_floor_heat_loss=l*.5,house_heat_loss_scale=s,
    **(dict(two_zone_enabled=False,lower_floor_emitter={"F":F,"R":R}[z[1]]) if z[0]=="1" else dict(two_zone_enabled=True,upper_floor_emitter={"F":F,"R":R}[z[0]],lower_floor_emitter=F)))
  if l*s*(21-o)>kw*3.5: continue
  print(z,kw,l,s,int(o),round(float(ThermalModel(p).flow_target_for_indoor(21.,o)),2))
