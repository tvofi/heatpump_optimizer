"""Reviewer: the cells whose flow falls: steady room at the capped flow and at the base's flow, if the nameplate is true and if the first figure is."""
import os,sys
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters
M=sorted(mixing_valve.THROTTLING_MODES)[0]
for cb in (False,True):
 for kw,l,s,o in ((1.5,.1,1.5,-10.),(1.5,.2,1.,0.),(1.5,.2,.6,-20.),(1.5,.3,.6,0.),(3.,.2,1.5,-10.),(3.,.3,1.,-10.),(3.,.3,1.5,0.),(5.,.2,1.5,-20.),(5.,.3,1.,-20.),(5.,.3,1.5,-10.)):
  p=replace(ThermalParameters(),mixing_valve_mode=M,valve_flow_written=True,two_zone_enabled=False,lower_floor_emitter=E.EMITTER_FLOOR,heat_loss_coefficient=l,house_heat_loss_scale=s,max_electrical_power=kw,one_store=cb)
  a,b=(sum(e) for e in E.emitter_ends(p)); g=p.internal_gains; L=l*s; k=p.slab_heat_transfer_floored; un=replace(p,valve_flow_written=False)
  f,u=float(ThermalModel(p).flow_target_for_indoor(21.,o)),float(ThermalModel(un).flow_target_for_indoor(21.,o))
  row=f"combi={cb} {kw} kW loss {l} x{s} {o:.0f} C: uncapped {u:.1f} written {f:.1f} pump share {L*(21-o)/(kw*p.cop_nominal_floored):.2f}"
  for n,c in (("nameplate",a),("first",b)):
   z=c*k/(c+k); row+=f" | {n} true: room {(z*u+L*o+g)/(z+L):.1f} -> {(z*f+L*o+g)/(z+L):.1f}"
  print(row)
