#!/usr/bin/env python3
"""mut.py <list.json>: each [file, old, new] alone in a copy of the tree, judged by the new checks."""
import json,os,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
H=os.environ['HOME']; R='$REPO'; P='custom_components/heatpump_optimizer/'
src=open(H+'/sl_dev.py').read()
def one(i_m):
    i,(f,a,b)=i_m; d=f'{H}/mutw/{i}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    for x in('custom_components','tests/hastub'): shutil.copytree(f'{R}/{x}',f'{d}/{x}',ignore=shutil.ignore_patterns('__pycache__'))
    for x in os.listdir(f'{R}/tests'):
        if x.endswith(('.py','.json')) and not x.startswith('features'): shutil.copy(f'{R}/tests/{x}',f'{d}/tests/{x}')
    p=f'{d}/{P}{f}'; t=open(p).read()
    if t.count(a)!=1: return i,f,a[:60],f'NOT UNIQUE {t.count(a)}'
    open(p,'w').write(t.replace(a,b)); open(f'{d}/dev.py','w').write(src.replace(R,d))
    r=subprocess.run(['timeout','200',sys.executable,'dev.py'],cwd=d,env={**os.environ,'PYTHONPATH':'tests/hastub'},capture_output=True,text=True)
    red=sorted({l.strip()[5:90] for l in r.stdout.split('\n') if l.strip().startswith('FAIL')})
    shutil.rmtree(d); return i,f,a[:60].replace('\n','|'),('killed: '+red[0] if red else 'killed: crash '+(r.stderr.strip().split('\n') or [''])[-1][:80]) if r.returncode else 'SURVIVED'
ms=json.load(open(sys.argv[1]))
with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 2) as ex:
    for r in ex.map(one,enumerate(ms)): print(*r,sep='\t',flush=True)
