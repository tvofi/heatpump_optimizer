import subprocess,sys,os,shutil,re
from concurrent.futures import ThreadPoolExecutor
S=os.path.expanduser('WORK'); C='custom_components/heatpump_optimizer/'
M=[('offset_flag',C+'heat_curve.py','        held.send_failed = True\n        log_held(entry, "heat_curve_write", True','        log_held(entry, "heat_curve_write", True','features_model'),
('stored_flag',C+'heat_curve.py','        state_for(entry).send_failed = True\n','','features_model'),
('stale_reg',C+'heat_curve.py','write=write_setpoint, cooling=True, stale=True)','write=write_setpoint, cooling=True)','features_actuation'),
('valve_owes',C+'coordinator.py','valve.problem):\n            return True','valve.problem):\n            return False','features_cycle'),
('handback',C+'coordinator.py','if not (actuated or self._entry_released):','if False:','features_cycle'),
('land_deliver',C+'off_restore.py','(restorer is None or restorer.is_entity) and not delivers_to','False and not delivers_to','features_actuation'),
('release_owed',C+'pump_arbiter.py','return not release  # a step','return True  # a step','features_actuation'),
('latch_import_null',C+'pump_arbiter.py','from . import arbiter_record,','from . import arbiter_record,  # inert\n' if 0 else 'from . import  arbiter_record,','features_actuation')]
def run(m):
    n,f,a,b,t=m; d=f'{S}/m_{n}'
    shutil.copytree(f'{S}/h54',d,ignore=shutil.ignore_patterns('dev','.git','node_modules'),dirs_exist_ok=True)
    s=open(f'{d}/{f}').read(); assert s.count(a)==1,(n,s.count(a)); open(f'{d}/{f}','w').write(s.replace(a,b))
    r=subprocess.run([sys.executable,f'tests/{t}.py'],cwd=d,env={**os.environ,'PYTHONPATH':'tests/hastub'},capture_output=True,text=True,timeout=400)
    o=r.stdout+r.stderr; F=[l.strip()[:150] for l in o.splitlines() if l.strip().startswith('FAIL')]
    open(f'{S}/log/mut_{n}.log','w').write(f'mutant {n} test {t} rc={r.returncode} fails={len(F)}\n'+'\n'.join(F)+'\n'+o.splitlines()[-1][:200]+'\n')
    return f'{n} {t} rc={r.returncode} fails={len(F)} {F[:1]}'
def _t(m):
    try: return run(m)
    except BaseException as x: return f"{m[0]} ERR {x!r}"[:300]
with ThreadPoolExecutor(3) as e:
    for m,x in zip(M,e.map(lambda m:_t(m),M)): print(x,flush=True)
