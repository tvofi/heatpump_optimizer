"""Mutants of the lines this join resolved; judged by the two pin functions that hold them. Works on its own copy of the tree."""
import subprocess,os,sys
T=os.path.expanduser('~/mut'); C='custom_components/heatpump_optimizer/'
run="""import sys; sys.path[:0]=['tests/hastub','tests','custom_components']
import guard_pins as g
bad=[]
for f in ('_r12_safety_s0_pins','_r12_late_repairs_pins','_r12_i2_over_batche_pins','_r12_batch_e_kill36_pins','_r12_batch_e_v13_pins'):
    try: bad+=[k[:60] for k,v in getattr(g,f)().items() if not v]
    except Exception as e: bad.append(f+' raised '+type(e).__name__)
print('RED' if bad else 'green',bad)"""
M=[('null',None,'',''),
('map: stop dropped','pump_arbiter.py','_space_limit_c(inp) or math.inf, math.inf if stop_c is None else stop_c)','_space_limit_c(inp) or math.inf)'),
('hold: stop dropped','pump_arbiter.py','ceiling = min(_heat_ceiling_c(inp.config), math.inf if stop_c is None else stop_c)','ceiling = _heat_ceiling_c(inp.config)'),
('feedback: stop dropped','pump_arbiter.py','        highs.append(stop_c)','        pass'),
('return offset dropped','pump_arbiter.py','is None else _as_target(inp.config, stop)\n\n\nclass','is None else stop\n\n\nclass'),
('probe rule off','tank_memory.py','    if not one_store:\n        return StoreProbes','    if True:\n        return StoreProbes'),
('read_lower ignored','tank_memory.py','    if read_lower and dhw_id is not None','    if dhw_id is not None'),
('single probe not taken','tank_memory.py','direct = buffer if probes.direct_dhw == "buffer" else dhw','direct = dhw'),
('lower probe kept','tank_memory.py','buffer if probes.read_lower else InputReading(buffer.key, None)','buffer'),
('flow target +1','thermal_model.py','[outdoor_temp], [indoor_target])[0]','[outdoor_temp], [indoor_target])[0] + 1.0'),
('heat below dropped','zone_physics.py','        weather.store_below_kw, two_tank','        None, two_tank'),
('live ok_value to value','coordinator.py','("dhw_temperature", dhw.ok_value)','("dhw_temperature", dhw.value)'),
('plan stay combi off','emitter_learning.py','    if p.one_store:\n        return "combi"','    if False:\n        return "combi"'),
('store_frozen dropped','emitter_learning.py','or cooling or store_frozen)','or cooling)')]
def one(m):
    n,f,a,b=m
    if f:
        p=T+'/'+C+f; s=open(p).read(); assert s.count(a)==1,(n,s.count(a)); open(p,'w').write(s.replace(a,b))
    r=subprocess.run([sys.executable,'-B','-c',run],cwd=T,capture_output=True,text=True)
    if f: open(p,'w').write(s)
    print(f'{n:26s}',(r.stdout.strip().split('\n') or [''])[-1][:200] or r.stderr[-200:],flush=True)
for m in M: one(m)
