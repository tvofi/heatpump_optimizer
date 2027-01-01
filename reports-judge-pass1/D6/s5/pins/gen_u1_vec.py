import subprocess,json,time,os
from pathlib import Path
W=Path('$PINS/u1'); (W/'vec').mkdir(exist_ok=True)
C=lambda n: str(W/'case'/n)
cases=sorted(p.name for p in (W/'case').iterdir())
pin=('pin',str(W/'tree/7952d8f9'))
jobs=[]
new=[pin]+[(n,C(n)) for n in cases]+[(r,str(W/'tree'/r)) for r in ('fea8c79dcf','9061fbd3d')]+[('current','$TREE')]
old=[pin]+[(n,C(n)) for n in cases if n[3:5] in ('56','57','58') or n.startswith('study')]+[('fea8c79dcf',str(W/'tree/fea8c79dcf'))]
first=[pin]+[(n,C(n)) for n in cases if n[3:6] in ('56f','56g','56h') or n[3:5] in('58','73','57')]
late=[pin]+[(n,C(n)) for n in cases if n[3:5] in('58','73')]
for code,lst in (('9b111749ab',new),('fea8c79dcf',old),('a9e40007d1',first),('6dbbbf1bf5',late)):
    for name,tree in lst:
        out=W/'vec'/f'{code}__{name}.json'
        if out.exists(): continue
        t=time.time()
        r=subprocess.run(['python3','-B',str(W/'code'/code/'tools/audit/archscore/vector.py'),tree],capture_output=True,text=True,env=dict(os.environ,OMP_NUM_THREADS='1'))
        if r.returncode: print('FAIL',code,name,r.stderr[-500:],flush=True); continue
        v=json.loads(r.stdout); v['_seconds']=round(time.time()-t,1)
        out.write_text(json.dumps(v)); print(code,name,v['_seconds'],flush=True)
print('DONE')
