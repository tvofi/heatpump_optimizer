import json,subprocess,sys,copy
from concurrent.futures import ThreadPoolExecutor
P='dev/audit/rounds/round13/PLAN/'; C=P+'closing_mc.py'; D='tools/plan/durations.json'
import os; H='./mc/'; os.makedirs(H,exist_ok=True)
plan=json.load(open(P+'PLAN.json'))
def edges(name,rm,add=()):
    p=copy.deepcopy(plan)
    for g in p['groups']:
        g['after']=[a for a in g['after'] if (g['group'],a) not in rm]+[b for (x,b) in add if x==g['group'] and b not in g['after']]
    f=H+name+'.json'; json.dump(p,open(f,'w')); return f
S='R13-SEAM-SPEED'; w=['R13-STEP-INPUT','R13-NZONE-ROOM-LAW','R13-THERMOSTAT','R13-SEAM-OBJECTIVE','R13-WHAT-IF-PAGE']
V=[('base',P+'PLAN.json',[],None)]
V+=[('drop '+x[4:],edges('d'+x,{(x,S)}),[],None) for x in w]
V+=[('drop all five',edges('all',{(x,S) for x in w}),[],None),('add SPEED after SOLVE-RECORD',edges('add',set(),[(S,'R13-SEAM-SOLVE-RECORD')]),[],None)]
ww=130.8
for k in (.5,.67,.8,1.25,1.5): V.append((f'week x{k}',P+'PLAN.json',['--week-weight',str(ww*k)],None))
V+=[('unlimited',P+'PLAN.json',['--unlimited'],None),('before-reset 0',P+'PLAN.json',['--allowance-before-reset','0'],None),('before-reset .3',P+'PLAN.json',['--allowance-before-reset','.3'],None),('cap2',P+'PLAN.json',['--coordinator-cap','2'],None),('late 0 0',P+'PLAN.json',['--late','0','0'],None),('late 55 80',P+'PLAN.json',['--late','55','80'],None)]
def src(name,subs):
    s=open(C).read()
    for a,b in subs: assert a in s,(name,a); s=s.replace(a,b)
    f=H+name+'.py'; open(f,'w').write(s); return f
V+=[('L weight 3.5',P+'PLAN.json',[],src('l35',[('"L": 2.5','"L": 3.5')])),
 ('hours: median=table (not .65)',P+'PLAN.json',[],src('med1',[('P75[size[x]] * 0.65','P75[size[x]]')])),
 ('hours x0.7',P+'PLAN.json',[],src('h07',[('P75[size[x]] * 0.65','P75[size[x]] * 0.455')])),
 ('sigma x1.5',P+'PLAN.json',[],src('s15',[('/ 0.6745','/ 0.6745 * 1.5')])),
 ('redo 15% groups',P+'PLAN.json',[],src('redo',[("        if x in NOTE:\n            hours[x] += 4","        if rng.random() < 0.15:\n            hours[x] *= 2\n        if x in NOTE:\n            hours[x] += 4")]))]
def go(v):
    n,f,a,s=v; r=subprocess.run([sys.executable,s or C,'--plan',f,'--durations',D,'--runs','600',*a],capture_output=True,text=True)
    if r.returncode: return n,r.stderr[-300:]
    j=json.loads(r.stdout); return n,j['p50'],j['p80'],j['week_weight'],j['cuts_p50']
with ThreadPoolExecutor(4) as e:
    for r in e.map(go,V): print(*r,flush=True)
print(json.load(open(D))['sizes_hours'])
