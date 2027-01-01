"""v05c_split.py: which half of v05_entities.py's `progs` arm caused each new failure: the two self-tests and review_carry's own refusal, over the unedited tree,
the skipped entries alone, and the emptied sampled refusals alone. RUN: $HOME/venv-ci/bin/python3 v05c_split.py CLONES_DIR (w1..w3)"""
import json, threading
from common import *
import inventory as inv; from v03_selftest_skip import skip
W=os.path.expanduser('~/work/'); E={}
for l in open(W+'sample40.txt'):
    if l.strip(): p,a,b=l.split(' ')[0].rsplit(':',2); E.setdefault(p,set()).add((int(a),int(b)))
B={p for v in json.load(open(W+'blind.json')).values() for p in v}
def go(c,arm):
    for name,a in (('tick',['python3','-I','tools/audit/seat/orchestrator_tick.py','--self-test']),('case_select',['env','PYTHONPATH=tests/hastub','python3','tests/case_select.py','--self-test'])):
        reset(c)
        if arm in ('sample','both'):
            for p,S in E.items():
                t=open(f'{c}/{p}').read() if arm=='both' else inv.read(p)
                for s in sorted((s for s in inv.sites(p) if (s[0],s[1]) in S),reverse=True): m=inv.mutate(t,s); t=m.decode() if isinstance(m,bytes) else m
                open(f'{c}/{p}','w').write(t)
        if arm in ('skip','both'):
            for p in B: s=open(f'{c}/{p}').read(); open(f'{c}/{p}','w').write(skip(s,p,''))
        q=sbx(c,420,*a); print(arm,name,'rc',q.returncode,[l[:220] for l in (q.stdout+q.stderr).split('\n') if 'FAIL' in l][:4],flush=True)
d=sys.argv[1]; T=[threading.Thread(target=go,args=(f'{d}/w{i+1}',a)) for i,a in enumerate((sys.argv[2:] or ['base','skip','sample']))]; [t.start() for t in T]; [t.join() for t in T]; tail()
