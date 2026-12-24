"""Whole-day solves; what the arbiter would never serve is counted here on its own: heating under 5 minutes of a shared 15-minute step."""
import sys,time,random,json
sys.path[:0]=["tests","tests/hastub","custom_components"]
import numpy as np
from dataclasses import fields
from datetime import datetime
from heatpump_optimizer import thermal_model as tm, optimizer as O
served="serves_duty_legs" in {f.name for f in fields(O.OptimizationConfig)}
rng=random.Random(11); nr=np.random.default_rng(11); rows=[]
N=[0,0]; m0=O.minimize
def mm(*a,**k):
    r=m0(*a,**k); N[0]+=1; N[1]+=int(getattr(r,"nfev",0) or 0); return r
O.minimize=mm
for i in range(18):
    two=i%3==0; der=(0.,0.,.2)[i%3]; pmin=(0.,1.5,3.6)[(i//3)%3]; ctl=i%2==0
    p=tm.ThermalParameters(dhw_enabled=True,two_zone_enabled=two,dhw_tank_volume=rng.choice([180.,300.]),dhw_min_temp=45.,dhw_setpoint=55.,dhw_windows=[(6.,9.),(17.,22.)],dhw_daily_consumption=rng.choice([120.,200.]),min_electrical_power=pmin,max_electrical_power=4.,cop_partload_derate=der,heat_loss_coefficient=rng.choice([.12,.18]),room_thermal_mass=rng.choice([4.,8.]))
    kw={"serves_duty_legs":ctl} if served else {}
    cfg=O.OptimizationConfig(clamp_planned_levels=pmin>0,**kw); n=96
    out=rng.choice([-10.,0.,8.])+3*np.sin(np.arange(n)/96*2*np.pi); pr=np.repeat(nr.uniform(.3,3.,24),4)
    N[:]=[0,0]; t=time.process_time()
    r=O.HeatPumpOptimizer(tm.ThermalModel(p),cfg).optimize(inputs=O.SolveInputs(state=tm.ThermalState(room_temperature=20.8,slab_temperature=24.,upper_floor_temperature=20.8,lower_floor_temperature=20.8,dhw_temperature=48.,outdoor_temperature=float(out[0]),dhw_hours_since_legionella=20.),forecast=O.ForecastSeries(prices=pr,outdoor_temps=out,wind_speeds=np.full(n,2.),precipitation=np.zeros(n),solar_radiation=np.zeros(n)),start_time=datetime(2026,1,15,0,0)))
    s=np.asarray(r.power_schedule,float)[:n]; d=np.asarray(r.dhw_power_schedule,float)[:n]
    both=(s>1e-3)&(d>1e-3); lost=both&(15*s/np.where(both,s+d,1)<5-1e-6)
    peak=float((s+d).max())
    rows.append(dict(i=i,two=two,derate=der,pmin=pmin,ctl=ctl,unserved=int(lost.sum()),kwh_unserved=round(float(s[lost].sum())/4,3),obj=round(r.objective_value,3),breach=round(r.dhw_breach_cost,2),room=round(float(min(r.room_temp_trajectory)),2),tank=round(float(min(r.dhw_temp_trajectory)),1),dhw=round(float(d.sum())/4,2),peak=round(peak,2),desc=N[0],ev=N[1],cpu=round(time.process_time()-t,1)))
    print(json.dumps(rows[-1]),flush=True)
