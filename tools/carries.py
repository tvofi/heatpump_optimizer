"""The carries the design left unmeasured, one plan each on this tree. usage: carries.py TREE"""
import sys,os; os.chdir(sys.argv[1]); sys.path[:0]=['tests','custom_components','tests/hastub','.']
from datetime import datetime
import numpy as np
from dataclasses import replace
from profiles import solve_inputs
from heatpump_optimizer import optimizer as om, thermal_model as tm
from heatpump_optimizer.zone_groups import ZoneGroupSpec
N=96; S=datetime(2026,1,15)
price=1.2+0.7*np.sin((np.arange(N)/4-9)*np.pi/12)
def run(label,cfg,out_c,since=24.0,tank=50.0,buf=38.0,**over):
    p=tm.ThermalParameters.from_config({"dhw_enabled":True,"mixing_valve_mode":"manual","min_electrical_power":0.6,**cfg})
    if over: p=replace(p,**over)
    o=om.HeatPumpOptimizer(tm.ThermalModel(p),om.OptimizationConfig(horizon_hours=24,time_step_minutes=15))
    out=np.full(N,float(out_c)); st=tm.ThermalState(room_temperature=21.,slab_temperature=24.,upper_floor_temperature=21.,lower_floor_temperature=21.,dhw_temperature=tank,buffer_tank_temperature=buf,outdoor_temperature=float(out_c),dhw_hours_since_legionella=since)
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=price,outdoor_temps=out,start_time=S))
    sp,d=np.array(r.power_schedule),np.array(r.dhw_power_schedule if len(r.dhw_power_schedule) else np.zeros(N)); hrs=np.arange(N)/4
    w=o.model.simulate_trajectory_with_dhw(st,sp,d,tm.WeatherSeries(outdoor_temps=out),step_hours=hrs)
    full=o.model.simulate_trajectory_with_dhw(st,np.zeros(N),np.full(N,p.max_electrical_power),tm.WeatherSeries(outdoor_temps=out),step_hours=hrs)
    need=np.asarray(r._dhw_requirement,float); miss=np.maximum(need-np.asarray(w[4])[1:]-.05,0).sum()/4; tap=p.dhw_store.tap_temp_for_store(np.asarray(w[4])[1:])
    print(f"{label:46s} {r.status[:8]} layout={p.topology_layout} miss {miss:7.2f} tap<{p.dhw_min_temp:.0f}: {np.maximum(p.dhw_min_temp-tap,0).sum()/4:6.2f} K h | tank peak {max(w[4]):5.1f} (full power {max(full[4]):5.1f}) cycle wants {p.dhw_disinfection_temp} | room min {min(np.min(w[2] if p.two_floors else w[0]),9e9):5.1f} | {sp.sum()/4+d.sum()/4:5.1f} of {p.max_electrical_power*24:.0f} kWh",flush=True)
combi={"combi_store":"layered","dhw_tank_volume":200.0,"buffer_tank_volume":300.0,"dhw_legionella_enabled":True,"dhw_combi_legionella_force":True,"buffer_max_temp":70.0}
slab={"two_zone_mode":"on","topology_layout":"valve_upper_direct_slab"}
for lim in (None,50.0,60.0):
    for kind in ("layered","uniform"):
        run(f"2,18,22,24 slab direct {kind} limit {lim}",{**combi,**slab,"combi_store":kind,"heat_pump_max_power":6.0,**({"heat_pump_max_outlet_temp":lim} if lim else {})},-5.0,since=200.0)
for out_c in (0.0,-15.0):
    for kind in ("layered","uniform"): run(f"4 500 l {kind} 5 kW at {out_c}",{**combi,"combi_store":kind,"heat_loss_coefficient":0.15,"heat_pump_max_power":5.0},out_c,since=200.0,tank=52.0)
own={"dhw_tank_volume":250.0,"buffer_tank_volume":200.0,"heat_pump_max_power":4.0,"heat_pump_max_outlet_temp":57.0}
for on in (True,False): run(f"11,19 57 C pump, disinfection {on}",{**own,"dhw_legionella_enabled":on},-5.0,since=200.0)
for kind in ("separate","layered"):
    g=(ZoneGroupSpec("a","a",emitter_kind="slab",slab_mass_kwh_per_k=4.0,slab_transfer_kw_per_k=0.5),ZoneGroupSpec("b","b",emitter_kind="direct",bypasses_valve=True))
    try: run(f"0 small direct group, {kind}",{**combi,"combi_store":kind} if kind!="separate" else {**own},-10.0,zone_groups=g,zone_loss_ratios=(1.0,0.3),max_electrical_power=6.0)
    except Exception as e: print("0",kind,repr(e)[:200])
