import sys,os,json; os.chdir(sys.argv[1]); sys.path[:0]=['dev/audit/harnesses','.','tests','custom_components','tests/hastub']
import numpy as np, r13_hot_water_step as H
from dataclasses import replace
from unittest import mock
from heatpump_optimizer.thermal_model import ThermalParameters as P, WeatherSeries
from profiles import solve_inputs
TRIAL=len(sys.argv)>2
if TRIAL:
    P.dhw_tank_setpoint=property(lambda s,o=P.dhw_tank_setpoint.fget: o(s) if s.one_store or s.pump_max_outlet_c is None else min(o(s),s.pump_max_outlet_c))
def go(a):
    sp,outlet,out_c,litres,seed=a
    opt,st,price,outd=H.built(H.house("own",False,litres,outlet=outlet,out_c=out_c),seed)
    opt.model.params.dhw_setpoint=sp
    st=replace(st,dhw_temperature=45.0)
    r=opt.optimize(inputs=solve_inputs(initial_state=st,prices=price,outdoor_temps=outd,start_time=H.START))
    d,s=np.array(r.dhw_power_schedule),np.array(r.power_schedule)
    w=opt.model.simulate_trajectory_with_dhw(st,s,d,WeatherSeries(outdoor_temps=outd),step_hours=np.arange(H.N)*H.DT%24,dt_hours=H.DT)
    t=np.array(w[4]); need=42.0
    return [float((price*d).sum()*H.DT),float((price*s).sum()*H.DT),float(d.sum()*H.DT),float(np.maximum(need-t,0).sum()*H.DT),float(t.max()),float(t.mean())]
from concurrent.futures import ProcessPoolExecutor
js=[(sp,o,c,l,s) for sp,o in ((55.,48.),(50.,45.),(55.,None),(50.,55.)) for c in (-12.,4.) for l in (200.,) for s in (1,2)]
if __name__=='__main__':
  with ProcessPoolExecutor(2) as ex:
      for j,r in zip(js,ex.map(go,js)): print(j,*('%.2f'%x for x in r))
