"""why.py <tree> <r1 harness>: the placement's ramp against the plan it leads to, and the hot-water reason the plan publishes; then a closed loop of 48 re-plans"""
import sys
tree=sys.argv[1]; H=sys.argv[2]; which=sys.argv[3]; H2=sys.argv[4] if len(sys.argv)>4 else 0; sys.argv=['limit.py',tree,'none']
exec(open(H+'/limit.py').read().split("if what=='cap'")[0])
from heatpump_optimizer import dhw_planner as dp
new=hasattr(tm,'store_as_two_tanks'); CAP={}
cls=[c for c in vars(dp).values() if isinstance(c,type) and '_dhw_legionella_due' in vars(c)][0]
due=cls._dhw_legionella_due; tmps=cls._dhw_plan_temps
def d2(self,h,**k):
    seq=[]
    def pt(*a,**kk):
        r=tmps(self,*a,**kk); seq.append((np.array(a[0]),r)); return r
    self._dhw_plan_temps=pt
    try: out=due(self,h,**k)
    finally: del self._dhw_plan_temps
    if seq: CAP['ramp']=seq[0]; CAP['run']=k['p_dhw_run']
    CAP['out']=out; return out
cls._dhw_legionella_due=d2
def setup(form,share):
    c={**B,**C,'buffer_max_temperature':70.}
    if new: c=tm.store_as_two_tanks(c); c['combi_store']=form; c['combi_charge_below']=share
    d=dict(FakeEntry(data=c).data); p=tm.ThermalParameters.from_config(d)
    return p,HeatPumpOptimizer(tm.ThermalModel(p),replace(OptimizationConfig.from_mapping(d),horizon_hours=24,time_step_minutes=30))
def solve(o,st,k0=0):
    h=((np.arange(48)+k0)/2)%24; pr=np.where(h<6,.6,np.where(h<10,2.,np.where(h<15,.8,np.where(h<21,1.8,1.2))))
    from datetime import timedelta
    return o.optimize(inputs=solve_inputs(initial_state=st,prices=pr,outdoor_temps=np.zeros(48),wind_speeds=np.zeros(48),precipitation=np.zeros(48),solar_radiation=np.zeros(48),start_time=datetime(2026,1,15)+timedelta(minutes=30*k0)))
S0=dict(room_temperature=21.,slab_temperature=23.,upper_floor_temperature=21.,lower_floor_temperature=21.,outdoor_temperature=0.,dhw_temperature=46.,buffer_tank_temperature=46.,dhw_hours_since_legionella=336.)
def reasons(r):
    x=getattr(r,'dhw_schedule',None) or getattr(r,'schedule',None); return getattr(r,'dhw_reasons',None) or [getattr(q,'dhw_reason',None) if not isinstance(q,dict) else q.get('dhw_reason') for q in (x or [])]
for form,share in ((('layered',0.),('uniform',.3),('uniform',.7)) if new and which=='one' else ((which,float(H2)),) if new else (('one',0.),)):
    p,o=setup(form,share); r=solve(o,tm.ThermalState(**S0)); t=np.array(r.dhw_temp_trajectory); pw=np.array(r.dhw_power_schedule); q,ramp=CAP['ramp']; due_,hr,st=CAP['out']
    print(f"\n{form} {share}: run kW {CAP['run']:.2f}; ramp says",np.round(ramp[:8],1),f"-> placed at step {st}")
    print("  plan top      ",np.round(t[max(0,(st or 0)-3):(st or 0)+4],1),"power",np.round(pw[max(0,(st or 0)-3):(st or 0)+3],2),"reasons at step",reasons(r)[st] if st is not None and len(reasons(r))>st else [a for a in dir(r) if 'reason' in a or 'legion' in a])
    if which!='one':
        s=tm.ThermalState(**S0); top=0; m=tm.ThermalModel(p); rec=[]
        for k in range(48):
            r=solve(o,s,k); st=CAP['out'][2]; end=[]
            w=tm.WeatherSeries(outdoor_temps=np.zeros(1),wind_speeds=np.zeros(1),precipitation=np.zeros(1),solar_radiation=np.zeros(1))
            hr=np.array([(k/2)%24]); T=m.simulate_trajectory_with_dhw(s,np.array(r.power_schedule[:1]),np.array(r.dhw_power_schedule[:1]),w,dt_hours=.5,dhw_draw_rates=m.dhw_draw_rates(hr),step_hours=hr,end_state=end)
            s=replace(end[0] if end else replace(s,room_temperature=float(T.room[-1]),slab_temperature=float(T.slab[-1]),upper_floor_temperature=float(T.upper[-1]),lower_floor_temperature=float(T.lower[-1]),dhw_temperature=float(T.dhw[-1]),buffer_tank_temperature=float(T.buffer[-1])),dhw_hours_since_legionella=336.+(k+1)/2); top=max(top,s.dhw_temperature); rec.append((st,round(s.dhw_temperature,1)))
            if s.dhw_temperature>=59.0: break
        print(f"  closed loop, plan walked as written: warmest top {top:.2f} after {len(rec)} re-plans; (placed step, top) first 24:",rec[:24],flush=True)
