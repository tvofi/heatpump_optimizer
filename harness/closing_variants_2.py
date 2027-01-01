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
V=[('note 4h->12h',P+'PLAN.json',[],src('n12',[(A,A.replace('4 *','12 *'))])),('note 4h->24h',P+'PLAN.json',[],src('n24',[(A,A.replace('4 *','24 *'))])),
('hours x1.25',P+'PLAN.json',[],src('h125',[('P75[size[x]] * 0.65','P75[size[x]] * 0.8125')])),('hours x0.75',P+'PLAN.json',[],src('h75',[('P75[size[x]] * 0.65','P75[size[x]] * 0.4875')])),
('week x0.75',P+'PLAN.json',['--week-weight',str(130.8*.75)],None),('week x1.25',P+'PLAN.json',['--week-weight',str(130.8*1.25)],None),
('approval 5 Jan',P+'PLAN.json',[],src('ap',[('start, still = rng.uniform(0, 24)','start, still = rng.uniform(48, 72)')])),
('help after HOT-WATER-STEP+SETTINGS',edges('hp',set(),[('R13-HELP-PAGE','R13-HOT-WATER-STEP'),('R13-HELP-PAGE','R13-SETTINGS-TABLE'),('R13-MESSAGE-PATH','R13-SETTINGS-TABLE')]),[],None),
('thermostat starts w/o speed+honest',edges('th',{('R13-THERMOSTAT',S),('R13-THERMOSTAT','R13-HONEST-SAVING')}),[],None),
('XL valve work in actuation',(lambda f:f)(edges('xl',set())),[],None)]
p=json.load(open(H+'xl.json'))
for g in p['groups']:
    if g['group']=='R13-NZONE-ACTUATION': g['size']='XL'
p['groups'].append(dict(next(g for g in p['groups'] if g['group']=='R13-NZONE-ACTUATION'),group='R13-NZONE-BARE-VALVES',size='L',after=['R13-NZONE-ACTUATION'],design='owed',live_carries=0))
for g in p['groups']:
    if g['group'] in('R13-NZONE-FORM',): g['after']=g['after']+['R13-NZONE-BARE-VALVES']
json.dump(p,open(H+'xl.json','w'))
def go(v):
    n,f,a,s=v; r=subprocess.run([sys.executable,s or C,'--plan',f,'--durations',D,'--runs','600',*a],capture_output=True,text=True)
    if r.returncode: return n,r.stderr[-300:]
    j=json.loads(r.stdout); return n,j['p50'],j['p80'],j['week_weight'],j['cuts_p50']
with ThreadPoolExecutor(4) as e:
    for r in e.map(go,V): print(*r,flush=True)
print(json.load(open(D))['sizes_hours'])
