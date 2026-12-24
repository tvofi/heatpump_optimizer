import sys; sys.path[:0]=["tests/hastub","custom_components","tests"]
import numpy as np, plant_cells as pc
from heatpump_optimizer import thermal_model as tm
n=24; W=tm.WeatherSeries(outdoor_temps=np.linspace(-6,4,n)); worst=0.; big=0.; cnt=0
for cell in ("joined tanks, supply probe","tanks joined, inlet buffer_bottom","tanks joined, inlet joining_pipe","pump outlet 55 C"):
  for outlet in (None,55.):
    for b,w in ((50.,30.),(54.,54.),(56.,20.),(60.,40.),(65.,40.)):
        p=pc.cell_plant(cell,pc.TWO_TANK,pump_max_outlet_c=outlet,buffer_max_temp=70.)
        m=tm.ThermalModel(p); s=pc.cell_state(b,w); u=np.full(n,1.5); h=1e-4
        U=np.vstack([u,u+h*np.eye(n)]); B=m.simulate_trajectory_batch(s,U,W)["buffer"]
        gb=(B[1:]-B[0])/h
        gs=np.array([(m.simulate_trajectory(s,U[i+1],W)[4]-m.simulate_trajectory(s,u,W)[4])/h for i in range(n)])
        worst=max(worst,abs(gb-gs).max()); big=max(big,abs(gs).max()); cnt+=1
print("gradient cases",cnt,"worst batch-minus-scalar",worst,"largest entry",big)
