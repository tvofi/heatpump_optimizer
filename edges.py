"""Seams as the plan names them, and the imports that cross them the wrong way.
usage: edges.py ROOT PLAN.json [--closure mod,mod]   (ROOT holds custom_components/heatpump_optimizer)"""
import ast,json,sys
from pathlib import Path
root=Path(sys.argv[1]); pkg=root/'custom_components/heatpump_optimizer'
plan=json.load(open(sys.argv[2]))
seam={}
for c in plan['components']:
    for m in (c['modules'].split() if isinstance(c['modules'],str) else c['modules']): seam[m.removesuffix('.py')]=c['seam'] if 'seam' in c else c['name']
# modules made since the plan was drawn, placed by what they own
NEW={'event_watch':'readings','tibber':'money','price_feed':'money','weather_feed':'readings','slot_use':'readings','solve_worker':'solve run','solve_lead':'solver','room_lift':'solve run','zone_spec':'settings','installation':'settings'}
mods={p.stem:p for p in pkg.glob('*.py')}
unplaced=sorted(m for m in mods if m not in seam and m not in NEW)
for m in mods:
    if m not in seam and m in NEW: seam[m]=NEW[m]
def imports(p):
    t=ast.parse(p.read_text(encoding='utf-8')); out=[]
    typing=set()
    for n in ast.walk(t):
        if isinstance(n,ast.If) and ast.unparse(n.test) in('TYPE_CHECKING','typing.TYPE_CHECKING'):
            for b in n.body:
                for x in ast.walk(b): typing.add(id(x))
    top={id(n) for n in t.body}
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom) and n.level==1 and id(n) not in typing:
            where='top' if id(n) in top else 'lazy'
            if n.module is None:
                for a in n.names: out.append((a.name,[a.name],n.lineno,where))
            else: out.append((n.module.split('.')[0],[a.name for a in n.names],n.lineno,where))
    return out
G={m:imports(p) for m,p in mods.items()}
WRONG={'settings':None,'physics':{'readings','money','hot water','solver','solve run'},'readings':{'solver','solve run'}}
n=0
for m in sorted(mods):
    s=seam.get(m)
    if s in WRONG:
        for tgt,names,line,where in G[m]:
            ts=seam.get(tgt)
            if tgt in mods and ts and ts!=s and (WRONG[s] is None or ts in WRONG[s]):
                n+=1; print(f'{s:9s} -> {ts:10s} {m}.py:{line} {where} from {tgt} import {", ".join(names)}'[:230])
print('wrong-way imports:',n,'| unplaced modules:',unplaced)
def closure(m,seen=None):
    seen=set() if seen is None else seen
    for tgt,_,_,where in G[m]:
        if where=='top' and tgt in mods and tgt not in seen: seen.add(tgt); closure(tgt,seen)
    return seen
if '--closure' in sys.argv:
    for m in sys.argv[sys.argv.index('--closure')+1].split(','):
        c=closure(m); print(f'closure {m}: {len(c)}', ' '.join(sorted(c)))
