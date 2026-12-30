"""uniform.py <tree> <r1 harness dir>: due disinfection in a uniform (mixed) store, maximum 70 C so 60 C is allowed; charge-below share, start, outdoor and horizon varied"""
import sys
tree=sys.argv[1]; H=sys.argv[2]; sys.argv=['limit.py',tree,'none']
exec(open(H+'/limit.py').read().split("if what=='cap'")[0])
new=hasattr(tm,'store_as_two_tanks')
def g(share,start,out,hrs,since=336.,form='uniform',pmax=5.):
    c={**B,**C,'buffer_max_temperature':70.,'heat_pump_max_power':pmax}
    if new:
        c=tm.store_as_two_tanks(c); c['combi_store']=form
        if form=='uniform': c['combi_charge_below']=share
    d=dict(FakeEntry(data=c).data); p=tm.ThermalParameters.from_config(d); n=hrs*2
    o=HeatPumpOptimizer(tm.ThermalModel(p),replace(OptimizationConfig.from_mapping(d),horizon_hours=hrs,time_step_minutes=30))
    h=(np.arange(n)/2)%24; pr=np.where(h<6,.6,np.where(h<10,2.,np.where(h<15,.8,np.where(h<21,1.8,1.2))))
    st=tm.ThermalState(room_temperature=21.,slab_temperature=23.,upper_floor_temperature=21.,lower_floor_temperature=21.,outdoor_temperature=out,dhw_temperature=start,buffer_tank_temperature=start if (not new or form=='uniform') else 38.,dhw_hours_since_legionella=since)
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=pr,outdoor_temps=np.full(n,out),wind_speeds=np.zeros(n),precipitation=np.zeros(n),solar_radiation=np.zeros(n),start_time=datetime(2026,1,15)))
    t=np.array(r.dhw_temp_trajectory); b=np.array(r.buffer_temp_trajectory)
    print(f"{form if new else 'one node':9s} share {share} start {start:.0f} out {out:+.0f} {hrs} h since {since:.0f} pump {pmax:.0f} kW | plan top {t[1:].max():.2f} at step {int(t[1:].argmax())} of {n} low {b[1:].max():.2f} | hw {sum(r.dhw_power_schedule)/2:.1f} max kW {max(r.dhw_power_schedule):.2f} space {sum(r.power_schedule)/2:.1f} | reached {bool((t>=59.99).any())}",flush=True)
for a in((.7,46.,0.,24),(.7,46.,0.,48),(.7,50.,7.,24),(.7,46.,-10.,24),(.3,46.,0.,24),(.5,46.,0.,24)): g(*a)
g(.7,46.,0.,24,pmax=9.); g(.7,46.,0.,24,since=20.)
if new: g(0.,46.,0.,24,form='layered')
