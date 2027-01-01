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
V=[]
def src(name,subs):
    s=open(C).read()
    for a,b in subs: assert a in s,(name,a); s=s.replace(a,b)
    f=H+name+'.py'; open(f,'w').write(s); return f
A='hours[x] += 4 * math.exp(rng.gauss(0, 0.5))'
V=[('step pass beside ledger',edges('sp',{('R13-SEAM-STEP-PASS','R13-SEAM-HOLD-LEDGER')},[('R13-SEAM-STEP-PASS','R13-SEAM-WRITE-DOOR')]),[],None),
('comments-production twice as long',P+'PLAN.json',[],src('cp',[('    rest = {}\n', '    hours["R12-TEXT-comments-production"] *= 2\n    rest = {}\n')]))]
def go(v):
    n,f,a,s=v; r=subprocess.run([sys.executable,s or C,'--plan',f,'--durations',D,'--runs','600',*a],capture_output=True,text=True)
    if r.returncode: return n,r.stderr[-300:]
    j=json.loads(r.stdout); return n,j['p50'],j['p80'],j['week_weight'],j['cuts_p50']
with ThreadPoolExecutor(4) as e:
    for r in e.map(go,V): print(*r,flush=True)
print(json.load(open(D))['sizes_hours'])
