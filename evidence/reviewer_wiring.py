"""features_model.py at the head: clean, with a failing oracle, and under the mutants that survive the oracles."""
import subprocess,sys,os,shutil
from concurrent.futures import ThreadPoolExecutor
H=os.environ['HOME']; M=H+'/mut'
def go(n):
    d=f'{M}/{n}'
    for x in ('dev','docs','tools','README.md','VERSION'):
        if os.path.exists(f'{H}/wt/{x}') and not os.path.exists(f'{d}/{x}'): os.symlink(f'{H}/wt/{x}',f'{d}/{x}')
    if not os.path.exists(d+'/tests/golden'): os.symlink(H+'/wt/tests/golden',d+'/tests/golden')
    q=subprocess.run([sys.executable,'tests/features_model.py'],cwd=d,capture_output=True,text=True,env={**os.environ,'PYTHONPATH':'tests/hastub'})
    fl=[l.strip()[5:110] for l in q.stdout.splitlines() if l.strip().startswith('FAIL ')]
    return n,q.returncode,len(fl),fl[:4],q.stdout.strip().splitlines()[-1:],q.stderr[-200:]
src=M+'/wiring'; shutil.rmtree(src,ignore_errors=True); shutil.copytree(M+'/control',src,symlinks=True)
p=src+'/tests/physics_metamorphic.py'; s=open(p).read(); o='fold_s == 7200.0 and gap_s == 7200.0'; assert s.count(o)==1; open(p,'w').write(s.replace(o,'fold_s == 7201.0'))
with ThreadPoolExecutor(4) as e:
    for r in e.map(go,sys.argv[1:]): print(*r,sep=' | ',flush=True)
