"""measured_heat_kw mutants at simulate_step's entry: oracle file and features_model.py, on own copies."""
import subprocess,sys,os,shutil,re
from concurrent.futures import ThreadPoolExecutor
H=os.environ['HOME'];M=H+'/mut'
def go(a):
    n,expr=a; d=f'{M}/{n}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(M+'/control',d,symlinks=True)
    p=d+'/custom_components/heatpump_optimizer/thermal_model.py'
    with open(p,'a') as f: f.write(f'''

_mut_orig = ThermalModel.simulate_step
def _mut(self, *a, **k):
    if k.get("measured_heat_kw") is not None:
        k["measured_heat_kw"] = {expr}
    return _mut_orig(self, *a, **k)
ThermalModel.simulate_step = _mut
''')
    out=[]
    for s in ('physics_metamorphic.py','features_model.py'):
        q=subprocess.run([sys.executable,'tests/'+s],cwd=d,capture_output=True,text=True,env={**os.environ,'PYTHONPATH':'tests/hastub'})
        out.append((s,'KILLED' if q.returncode else 'SURVIVED',[l.strip()[5:120] for l in q.stdout.splitlines() if l.strip().startswith('FAIL ')][:3]))
    return n,out
with ThreadPoolExecutor(2) as e:
    for r in e.map(go,[('meas_ignored','None'),('meas_x1.1','k["measured_heat_kw"]*1.1')]): print(*r,flush=True)
