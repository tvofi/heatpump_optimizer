import os,sys; sys.argv=["x","none:none"]; sys.path.insert(0,os.path.expanduser("~"))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from probe_phys import *
print("laws",em.LAWS)
N=96; t=np.arange(N)/4
wx=dict(outdoor_temps=-12.+3*np.sin((t-9)/24*2*np.pi),wind_speeds=np.full(N,3.),precipitation=np.zeros(N),solar_radiation=np.where((t>9)&(t<15),150.,0.))
pr=np.array([1.+.8*np.sin((h-13)/24*4*np.pi) for h in t])
for (a,b) in ((((R,),(R,)),((G,R),(G,R))),(((R,),(F,)),((G,R),(F,))),(((R,),(R,)),((R,),(G,R)))):
  for off in (0.,1.,-4.,8.):
    out=[]
    for h in (a,b):
        m=ThermalModel(mk(*h)); o=om.HeatPumpOptimizer(m,om.OptimizationConfig()); w=om.WeatherSeries(**{**wx,"outdoor_temps":wx["outdoor_temps"]+off})
        s=om._thermostat_held_state(m,st(),w,o.target); pw,end=o._compute_baseline_power(w,st(),0.25)
        cs=vs._valve_draw_circuits(m,st(),-9.,3.,0.)
        top=vs.valve_top_equilibrium(m,s,float(w.outdoor_temps[0]),3.,0.,0.)
        out.append([s.upper_floor_temperature,s.lower_floor_temperature,s.buffer_tank_temperature,float(np.sum(pw))/4,float(np.sum(pw*pr))/4,cs[0].top_c,end.upper_floor_temperature,end.lower_floor_temperature,end.buffer_tank_temperature,top and top.upper_floor_temperature])
    d=[None if x is None or y is None else x-y for x,y in zip(*out)]
    print(a,b,off,"A",[x and round(x,4) for x in out[0]],"\n    diff",[x if x is None else float(f"{x:.2g}") for x in d],flush=True)
