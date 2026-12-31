import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import const
from dataclasses import replace
from cases import CASES
from heatpump_optimizer import away, thermal_model as tm
from heatpump_optimizer.thermal_model import *
for n in ("sep_weak","sep_1kw_500","uniform_flow","combi_real"):
  for outlet in (None,60.0,55.0,52.0):
    for der in (0.0,0.3):
      p=replace(ThermalParameters.from_config({const.CONF_DHW_ENABLED:True,**CASES[n]["data"]}),charge_offset_dhw_k=8.0,pump_max_outlet_c=outlet,cop_partload_derate=der); m=ThermalModel(p); s=p.dhw_store
      need=s.store_temp_for_tap(p.dhw_min_temp); cop=max(float(m.compute_cop_dhw(15.,need)),1.); heat=s.capacity_kwh_per_c*(need-22); P=p.max_electrical_power
      a=tm.power_for_heat_kw(p,cop,heat)/P
      b=tm.power_for_heat_kw(p,cop,heat/tm._top_charge_share(p))/P
      c=float(tm.dhw_added_power_kw(p,need,0.,heat/cop,cop))/P
      f=float(tm.dhw_heat_kw(p,cop,need,P)); d=heat/f if f>0 else float('inf')
      t,h=22.,0.
      while t<need and h<40: t=tm.store_step(s,t,tm.dhw_charge_kw(m,t,P,15.),0.,20.,.05)[0]; h+=.05
      print(n,outlet,der,"off",p.charge_offset_dhw_k,"need",round(need,1),"round1 %.2f share %.2f inverse %.2f forward %.2f | stepped %.2f"%(a,b,c,d,h))
