"""forms.py <tree>: a due disinfection under the entered store maximum or pump outlet limit, in every combi form; plan top and written set-point; then what the shortfall judge says"""
import sys
tree=sys.argv[1]; H=sys.argv[2]; sys.argv=['limit.py',tree,'none']
exec(open(H+'/limit.py').read().split("if what=='cap'")[0])
from heatpump_optimizer import running_cycle as rc
import inspect
print('judge',inspect.signature(rc.judge))
def go2(form,mx,outlet,start):
    cfg=tm.store_as_two_tanks({**B,**C,'buffer_max_temperature':mx,**({'heat_pump_max_outlet_temp':outlet} if outlet else {})}); cfg['combi_store']=form
    if form=='uniform': cfg['combi_charge_below']=.7
    d=dict(FakeEntry(data=cfg).data); p=tm.ThermalParameters.from_config(d); o=HeatPumpOptimizer(tm.ThermalModel(p),replace(OptimizationConfig.from_mapping(d),horizon_hours=24,time_step_minutes=30))
    h=np.arange(48)/2; pr=np.where(h<6,.6,np.where(h<10,2.,np.where(h<15,.8,np.where(h<21,1.8,1.2))))
    st=tm.ThermalState(room_temperature=21.,slab_temperature=23.,upper_floor_temperature=21.,lower_floor_temperature=21.,outdoor_temperature=0.,dhw_temperature=start,buffer_tank_temperature=38.,dhw_hours_since_legionella=336.)
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=pr,outdoor_temps=np.zeros(48),wind_speeds=np.zeros(48),precipitation=np.zeros(48),solar_radiation=np.zeros(48),start_time=datetime(2026,1,15)))
    t=np.array(r.dhw_temp_trajectory); b=np.array(r.buffer_temp_trajectory); lim=min(mx,outlet or 99)
    w=tm.dhw_step_target_c(p,True); ev=tm.dhw_step_target_c(p,False)
    print(f"{form:13s} max {mx:.0f} outlet {outlet or 0:.0f} active {p.legionella_cycle_active} | cycle write {w:.2f} everyday {ev:.2f} | plan top {t[1:].max():.2f} low {b[1:].max():.2f} over limit {max(t[1:].max(),b[1:].max())-lim:+.2f} | steps>=60: {(t>=59.99).sum()} hw kWh {sum(r.dhw_power_schedule)/2:.2f} status {str(r.status)[:30]}",flush=True)
for f in('unasked','layered','uniform','tank_in_tank'):
    for mx,ol in((50.,None),(55.,None),(58.,None),(62.,None),(70.,55.),(70.,None)): go2(f,mx,ol,46.)
