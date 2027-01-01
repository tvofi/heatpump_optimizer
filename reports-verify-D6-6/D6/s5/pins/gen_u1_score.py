import json,sys,subprocess
from pathlib import Path
W=Path('$PINS/u1')
def vec(code,n): return json.loads((W/'vec'/f'{code}__{n}.json').read_text())
def score(code):
    d=str(W/'code'/code/'tools/audit')
    p='import sys,json; sys.path.insert(0,%r); from archscore import score\n' % d
    return p
for code in ('fea8c79dcf','a9e40007d1','6dbbbf1bf5','9b111749ab'):
    names=sorted(p.stem.split('__')[1] for p in (W/'vec').glob(code+'__*.json') if p.stem.split('__')[1].startswith(('rt_','pin')))
    prog=score(code)+'''W=%r; code=%r
base=json.load(open(W+'/vec/'+code+'__pin.json'))
for n in %r:
    d=score.delta(base,json.load(open(W+'/vec/'+code+'__'+n+'.json')))
    v=json.load(open(W+'/vec/'+code+'__'+n+'.json'))
    print(code,n,d['dS'],d['verdict'],d['rises'],'dup',v['duplication_copies'],'lit',v['literal_clone_copies'],'fp',v['coord_footprint'])
''' % (str(W),code,[n for n in names])
    print(subprocess.run(['python3','-B','-c',prog],capture_output=True,text=True))if False else None
    r=subprocess.run(['python3','-B','-c',prog],capture_output=True,text=True); print(r.stdout,r.stderr[-500:])
for code in ('fea8c79dcf','9b111749ab'):
    for n in ('study_static','study_instance','fea8c79dcf'):
        f=W/'vec'/f'{code}__{n}.json'
        if f.exists(): v=json.loads(f.read_text()); print(code,n,'footprint',v['coord_footprint'])
for n in ('9b111749ab__9061fbd3d',):
    print(n,vec(*n.split('__'))['literal_clone_copies'],vec(*n.split('__'))['hub_solve_writes'])
