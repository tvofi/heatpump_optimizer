"""Reviewer-built production mutants run against tests/physics_metamorphic.py at the head (own copies)."""
import subprocess,sys,shutil,os,re
from concurrent.futures import ThreadPoolExecutor
W=os.environ['HOME']+'/wt'; M=os.environ['HOME']+'/mut'
C='custom_components/heatpump_optimizer/'
A=[
('control',None,None,None),
('store_refused_not_booked','thermal_model.py',"refused, d_temp = (d_temp - cap) * capacity, cap","refused, d_temp = 0.0, cap"),
('store_draw_overbooked','thermal_model.py',"    return new_temp, refused, injected, draw\n","    return new_temp, refused, injected, draw_nominal_kw\n"),
('solar_x10','thermal_model.py',"            / 1000.0  # W → kW","            / 100.0  # W → kW"),
('inter_zone_sign','thermal_model.py',"q_inter = p.inter_zone_transfer * (T_lower - T_upper)","q_inter = p.inter_zone_transfer * (T_upper - T_lower)"),
('inter_zone_onesided','thermal_model.py',"q_slab_to_lower - q_loss_lower - q_inter +","q_slab_to_lower - q_loss_lower +"),
('internal_double_upper','thermal_model.py',"q_internal * (1.0 - p.upper_floor_area_ratio)","q_internal * 1.0"),
('slab_flux_lost_1z','thermal_model.py',"(thermal_power - q_slab_to_room) / p.slab_thermal_mass","(thermal_power - 0.9 * q_slab_to_room) / p.slab_thermal_mass"),
('fuel_no_dt','valve_store.py',"math.fsum((cost * source_kw).tolist()) * dt","math.fsum((cost * source_kw).tolist())"),
('elapsed_wall','drift.py',"(utc_instant(newer) - utc_instant(older)).total_seconds()","(newer - older).total_seconds()"),
('steps_wall','drift.py',"    if tz is None:\n        return [start + step * (offset + i) for i in range(n)]\n    base","    if True:\n        return [start + step * (offset + i) for i in range(n)]\n    base"),
('refill_cop_plain','optimizer.py',"            if cop_store != cop:","            if False:"),
('settle_sign','optimizer.py',"        electrical = stored_gap / cop\n","        electrical = -stored_gap / cop\n"),
('start_gap_dropped','optimizer.py',"        return end - self._start_gap_cost(","        return end - 0.0 * self._start_gap_cost("),
('baseline_10pct','optimizer.py',"            baseline_power[i] = power\n","            baseline_power[i] = 1.1 * power\n"),
('drop_deferred_from_savings','optimizer.py',"        savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())","        savings = baseline_cost - predicted_cost - sum(fuel_cost.values())"),
('provenance_share','external_heat.py',"return origin, fire_share_of(origin, e), anchor","return origin, 1.0, anchor"),
]
def run(a):
    n,f,o,r=a; d=f'{M}/{n}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    for x in ('custom_components','tests'): shutil.copytree(f'{W}/{x}',f'{d}/{x}',ignore=shutil.ignore_patterns('golden','__pycache__'))
    if f:
        p=f'{d}/{C}{f}'; s=open(p).read(); k=s.count(o)
        if k==0: return n,'NOT-APPLIED','' 
        open(p,'w').write(s.replace(o,r))
    q=subprocess.run([sys.executable,'tests/physics_metamorphic.py'],cwd=d,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'})
    fl=[l.strip()[5:95] for l in q.stdout.splitlines() if l.strip().startswith('FAIL ')]
    return n,('KILLED' if q.returncode else 'SURVIVED'),(fl or q.stderr[-200:])
with ThreadPoolExecutor(3) as e:
    for n,s,f in e.map(run,A): print(s,n,f if s!='SURVIVED' else '',flush=True)
