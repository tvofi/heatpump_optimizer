"""Random houses, seeded: objective + priced hot-water miss, cost, CPU of one solve. argv: kind seed_from seed_to"""
import os,sys,time
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ[v]="1"
sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np, random
from datetime import datetime
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.dhw_planner import hot_water_gaps
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
kind,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T0=datetime(2026,1,14)
for s in range(a,b):
    R=random.Random(1000+s); H=R.choice((12,24)); n=H*4; vol=R.choice((300.0,500.0,750.0,1000.0)); out=R.uniform(-12,8)
    kw=dict(buffer_tank_volume=vol,buffer_max_temp=R.choice((60.0,70.0)),max_electrical_power=R.choice((3.0,5.0,6.0)),mixing_valve_mode=R.choice(("manual","smart_write")))
    if kind=="combi":
        kw.update(two_zone_enabled=R.random()<.3,dhw_enabled=True,dhw_combi_tank_enabled=True,combi_dhw_effectiveness=R.uniform(.7,.95),combi_potable_volume_l=R.choice((0.0,40.0,150.0)),pump_max_outlet_c=R.choice((None,55.0,60.0)))
        if kw["mixing_valve_mode"]=="smart_write": kw["valve_write_configured"]=True
    else: kw.update(two_zone_enabled=kind=="two",dhw_enabled=False,upper_floor_thermal_mass=R.uniform(2,8),lower_floor_thermal_mass=R.uniform(2,8),upper_floor_heat_loss=R.uniform(.05,.12),lower_floor_heat_loss=R.uniform(.04,.1))
    p=ThermalParameters(**kw); t=np.arange(n)/4
    pr=np.abs(R.uniform(.5,1.5)+R.uniform(.2,1.2)*np.sin(2*np.pi*(t-R.uniform(0,24))/R.choice((12,24)))+np.array([R.gauss(0,.05) for _ in range(n)]))
    w=O.ForecastSeries(prices=pr,outdoor_temps=out+2*np.sin(t/4),wind_speeds=np.full(n,2.0),precipitation=np.zeros(n),solar_radiation=np.maximum(0,150*np.sin(np.pi*(t-8)/8))*(t<16)*(t>8))
    st=ThermalState(room_temperature=20.6,slab_temperature=23.0,upper_floor_temperature=20.6,lower_floor_temperature=20.6,buffer_tank_temperature=R.uniform(28,55),dhw_temperature=48.0,outdoor_temperature=out)
    o=O.HeatPumpOptimizer(ThermalModel(p),O.OptimizationConfig(horizon_hours=H,target_temp=21.0,min_temp=R.choice((19.5,20.3)),max_temp=R.choice((21.8,23.0)),clamp_planned_levels=True))
    c=time.process_time(); r=o.optimize(inputs=O.SolveInputs(state=st,forecast=w,start_time=T0)); c=time.process_time()-c
    print(kind,s,H,f"{vol:.0f} out {out:.0f} obj {r.objective_value:.4f} miss {getattr(r,'dhw_breach_cost',0) or 0:.0f} cost {r.predicted_cost:.3f} cpu {c:.1f} {r.solver_status if hasattr(r,'solver_status') else ''}",flush=True)
