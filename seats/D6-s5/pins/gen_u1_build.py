import sys,shutil,subprocess
from pathlib import Path
W=Path('$PINS/u1')
A=W/'code/9b111749ab/tools/audit/archscore'
sys.path.insert(0,str(A/'planted')); sys.path.insert(0,str(A))
import cases
want='09 45 56_ 56c 56d 56e 56f 56g 56h 57_ 57b 57d 57e 57f 57g 57h 58_ 58b 58c 73'.split()
for c in cases.cases():
    n=c['id']
    if n.startswith('rt_') and any(n[3:].startswith(w) for w in want):
        cases.build(c,W/'tree/7952d8f9',W/'case'/n); print('built',n,flush=True)
for kind in ('static','instance'):
    t=W/'case'/f'study_{kind}'; shutil.copytree(W/'tree/fea8c79dcf',t,dirs_exist_ok=True)
    r=subprocess.run([sys.executable,str(A/'planted/redteam/57_footprint_static_wrap.py'),str(t),kind],capture_output=True,text=True)
    print(kind,r.stdout,r.stderr[-600:])
