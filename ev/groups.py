"""The reviewer's own: does the learned gains profile this change moves reach the plan of a three-zone-group house? Base and head profile of one
day-60 cell of the audit's harness, one 24 h solve each; the null is the same profile twice. RUN from the tree: python3 groups.py <base A.json> <head A.json>"""
import sys,json,numpy as np
from dataclasses import replace
from datetime import datetime,timezone
sys.path[:0]=['tests/hastub','tests','custom_components']
from profiles import solve_inputs
from heatpump_optimizer import optimizer as om, thermal_model as tm, zone_groups as zg
A,B=({(r['scale_true'],r['gains'],r['noise'],r['interval'],r['seed']):r['reads']['60'] for r in json.load(open(f))['rows']} for f in sys.argv[1:3])
gr=tuple(zg.ZoneGroupSpec(f'g{i}',f'g{i}',rooms=(f'climate.r{i}',),sensor_entity=f'sensor.g{i}',thermal_mass_kwh_per_k=10/3,
    adjacency=((f'g{i+1}',0.05),) if i<2 else ()) for i in range(3))
def solve(row):
    p=replace(tm.ThermalParameters(),dhw_enabled=False,zone_groups=gr,house_heat_loss_scale=row['learned_scale'],internal_gains_profile=row['profile'])
    st=om.ThermalState(room_temperature=20.5,upper_floor_temperature=20.5,lower_floor_temperature=20.5,slab_temperature=24.0,outdoor_temperature=-2.0,buffer_tank_temperature=30.0)
    r=om.HeatPumpOptimizer(tm.ThermalModel(p),om.OptimizationConfig(horizon_hours=24.0,time_step_minutes=60.0)).optimize(inputs=solve_inputs(
      initial_state=st,prices=1+0.5*np.sin(2*np.pi*(np.arange(24)-8)/24),outdoor_temps=np.full(24,-2.0),start_time=datetime(2026,1,10,tzinfo=timezone.utc)))
    return p.nzone_active,p.several_zones,r.status,np.asarray(r.power_schedule),round(float(r.predicted_cost),3)
for k in((1.0,'eve',0.0,60,1),(1.25,'eve',0.05,60,1),(1.0,'c0.3',0.0,60,1)):
    a,n,b=solve(A[k]),solve(A[k]),solve(B[k])
    print(k,'groups',a[0],a[1],a[2],b[2],'| cost base',a[4],'head',b[4],'| plan kWh base',a[3].sum().round(2),'head',b[3].sum().round(2),'| largest step change',np.abs(a[3]-b[3]).max().round(3),'null',np.abs(a[3]-n[3]).max())
