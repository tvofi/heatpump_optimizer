"""The one differing no-solar cell: each tree's plan, scored by its own objective, with zone maxima."""
import sys; sys.path[:0]=["custom_components","tests"]
import numpy as np, harness  # noqa
from datetime import datetime
from heatpump_optimizer import optimizer as o
from profiles import solve_inputs
t=np.arange(96); sun=np.clip(np.sin((t-28)/40*np.pi),0,None)*(t>=28)*(t<68)
for ph in (28,30,32):
  p=o.ThermalParameters(two_zone_enabled=True); h=o.HeatPumpOptimizer(o.ThermalModel(p),o.OptimizationConfig(target_temp=21.0,min_temp=19.5,max_temp=22.0))
  cap=[]; real=o._multi_start_minimize
  def ms(ob,st,b,**k):
    r=real(ob,st,b,**k); cap.append((ob,k.get("args",()),r)); return r
  o._multi_start_minimize=ms
  r=h.optimize(inputs=solve_inputs(initial_state=o.ThermalState(room_temperature=21.0,slab_temperature=22.0,outdoor_temperature=4.0,upper_floor_temperature=21.0,lower_floor_temperature=21.0),prices=1.0+0.8*np.sin(2*np.pi*(t-ph)/48),outdoor_temps=4.0+3*sun,start_time=datetime(2026,4,15)))
  o._multi_start_minimize=real
  f=lambda n: np.max(np.asarray(getattr(r,n))) if getattr(r,n,None) is not None and np.size(getattr(r,n)) else None
  zs={n:round(float(f(n)),3) for n in r.__dataclass_fields__ if "temp_trajectory" in n and f(n) is not None and np.size(getattr(r,n))}
  np.save(sys.argv[1]+f".{ph}.npy",np.asarray(r.power_schedule))
  line=f"phase {ph} J={r.objective_value:.6f} cost={r.predicted_cost:.3f} deferred={r.deferred_energy_cost:.3f} savings={r.predicted_savings:.3f} max {zs}"
  if len(sys.argv)>2:
    x=np.load(sys.argv[2]+f".{ph}.npy"); ob,a,_=cap[-1]; line+=f" | other tree's plan under this objective {float(ob(x,*a)):.6f}"
  print(line)
