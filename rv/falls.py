"""Reviewer: steady room of a floor house whose real emitters are the nameplate's, on the flow each tree writes."""
import os,sys
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters
M=sorted(mixing_valve.THROTTLING_MODES)[0]
for kw,l in ((3.,.15),(3.,.2),(3.,.25),(4.,.3),(5.,.3)):
  p=replace(ThermalParameters(),mixing_valve_mode=M,valve_flow_written=True,two_zone_enabled=False,lower_floor_emitter=E.EMITTER_FLOOR,heat_loss_coefficient=l,max_electrical_power=kw)
  a,b=(sum(e) for e in E.emitter_ends(p)); g=p.internal_gains; row=f"{kw} kW el, loss {l}: nameplate/first {a/b:.2f}"
  for o in (-15.,-5.):
    f=float(ThermalModel(p).flow_target_for_indoor(21.,o)); k=p.slab_heat_transfer_floored; u=a*k/(a+k); row+=f" | {o:.0f} C: flow {f:.1f}, room {(u*f+l*o+g)/(u+l):.1f}"
  print(row)
