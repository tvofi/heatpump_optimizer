"""Reviewer: where a floor's written flow passes 45 C, can the pump make the heat at all? Model COP at that weather and water."""
import os,sys
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters
M=sorted(mixing_valve.THROTTLING_MODES)[0]
for carnot in (False,True):
 for kw,l,s,o in ((3.,.2,1.5,-10.),(3.,.3,1.5,0.),(5.,.2,1.5,-20.),(5.,.3,1.,-20.),(5.,.3,1.5,-10.),(8.,.3,1.5,-20.),(4.,.3,1.,-15.)):
  p=replace(ThermalParameters(),mixing_valve_mode=M,valve_flow_written=False,two_zone_enabled=False,lower_floor_emitter="floor",heat_loss_coefficient=l,house_heat_loss_scale=s,max_electrical_power=kw,cop_flow_carnot=carnot)
  m=ThermalModel(p); f=float(m.flow_target_for_indoor(21.,o)); a=sum(E.emitter_ends(p)[0]); k=p.slab_heat_transfer_floored; z=a*k/(a+k); L=l*s
  r=(z*45+L*o+p.internal_gains)/(z+L)
  try: c=float(m.compute_cop(o,flow_temp=f))
  except TypeError:
   import inspect; print(inspect.signature(m.compute_cop)); raise SystemExit
  need=L*(21-o)-p.internal_gains; have=c*kw; pr=(have+p.internal_gains)/L+o
  print(f"carnot={carnot} {kw} kW {l} x{s} {o:.0f} C: flow {f:.1f}, needs {need:.1f} kW, pump makes {have:.1f} (COP {c:.2f}) -> room at full power {min(pr,21):.1f}; room at 45 C {r:.1f}")
