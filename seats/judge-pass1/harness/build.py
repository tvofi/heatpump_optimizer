import sys,re,os,glob,json
sys.path.insert(0,'/root/work')
from must import *; import decide
OUT=H+'/judge-pass1'
L={}   # id -> hand log facts
for b in('jA','jD4','jN','jS','jM','jG','jX','jV'):
    for p in glob.glob(f'{H}/work/{b}/*.log'):
        t=open(p,errors='replace').read();n=os.path.basename(p)[:-4];i,arm=n.split('.',1)
        m=re.search(r'JUDGE rc=(\d+) secs=(\d+) load1_start=([\d.]+)',t)
        if m: 
            if b in('jA','jS') and i.startswith('D4') and os.path.exists(f'{H}/work/jD4/{n}.log'): continue
            tf=re.search(r'thread_factor=([\d.]+)',t)
            L.setdefault(i,{})[arm]=dict(rc=int(m[1]),load1=float(m[3]),tf=tf and tf[1],res=[x[7:] for x in t.splitlines() if x.startswith('RESULT') and not re.search('load1|thread_factor|swapins',x)],b=b)
# one run of D5/s1's harness prints every finding of that scope
_t=f'{H}/work/jM/D5-s1-02.base.log'
if os.path.exists(_t):
    _x=open(_t).read();_l=float(re.search(r'load1_start=([\d.]+)',_x)[1])
    for q,n in re.findall(r'RESULT finding_(\d+)=([\d.]+ units)',_x): L.setdefault(f'D5-s1-{q}',{})['base']=dict(rc=0,load1=_l,tf='1.000',res=[f'finding_{q}={n}'],b='jM')
    for p in glob.glob(f'{H}/work/jM/D5-s1-*.pert0.log'):
        i=os.path.basename(p)[:8]+os.path.basename(p)[8:].split('.')[0];m=re.search(r'RESULT finding_'+i[-2:]+r'=([\d.]+)',open(p,errors='replace').read())
        if i in L and 'base' in L[i]: L[i]['base']['pert']=m[1] if m else '0'
for p in glob.glob(f'{H}/work/j[NM]/*.same'):
    n=os.path.basename(p)[:-5];i,arm=n.split('.',1);s,a=open(p).read().split('.',1)
    if arm not in L.get(i,{}) and a in L.get(s,{}): L.setdefault(i,{})[arm]=L[s][a]
def num(s):
    m=re.search(r'-?\d+(?:\.\d+)?',str(s));return float(m[0]) if m else None
def match(f,a):
    x=num(f['evidence']['value'])
    for r in a['res']:
        for q in re.findall(r'(?<![\w.])-?\d+(?:\.\d+)?(?:e[+-]?\d+)?',r.split('=',1)[-1]):
            if x is not None and abs(float(q)-x)<=max(abs(x)*.03,1e-6): return r[:90]
ov=json.load(open(H+'/work/override.json')) if os.path.exists(H+'/work/override.json') else {}
J=dict(decide.J)
K=json.load(open(H+'/audit-r13-baseline/dev/audit/config/bugclasses.json'));K=set(K)|set(K.get('classes') or {})
HY={'I5','N-comment-style','N-copy-style','N-duplicated-rule','N-structure-blind','N-orphan-doc'}
def first(s,n=230):
    s=re.sub(r'\s+',' ',str(s or '')).strip();m=s[:n]
    return m if len(s)<=n else m[:max(m.rfind('. ')+1,m.rfind('; '),m.rfind(', '),120)].rstrip(' ;,')
rows_out=[];prob=[]
for f in F:
    i=f['id'];v=V[i][0];r=R.get(i) or {};o=ov.get(i,{});a=(L.get(i) or {});base=a.get('base')
    vt=v['vote'];sev=v.get('severity') or f['severity'];c=decide.C.get(i)
    if not c:
        for z in(str(v.get('class')),f['class_guess'],'I5'):
            z=z.split(' ')[0].strip('(),;:')
            if z in K: c=z;break
    verdict={'verify':'verified','weaken':'weakened','refute':'refuted','unresolved':'unreproduced'}[vt]
    hand=bool(base and base['rc']==0 or 'own' in a) or o.get('hand',False)
    got=match(f,base) if base and base['rc']==0 else None
    value=got or (f"{r['got']}" if r.get('got') is not None else None)
    if value and not got and r.get('perturbed') not in(None,''): value+=f" (perturbed {str(r['perturbed'])[:60]})"
    if verdict in('refuted',) : sev='none'
    if verdict=='weakened' and sev=='none': verdict='refuted'
    e=dict(id=i,verdict=verdict,severity=sev,value=value,measured='hand' if hand else 'row',votes=f"{vt}/{v.get('severity')}",stop_rule_class='hygiene' if c in HY and sev in('low','none') else f['stop_rule_class'])
    note={'verified':'','weakened':'Vote weighed: '+first(v.get('attacks')),'refuted':'Ruled out because: '+first(v.get('attacks')),'unreproduced':''}[verdict]
    if verdict=='weakened' and i[:3] in('D5-','D6-') and not o.get('value'): e['value']=f"{e['value']}; vote counts {first(v.get('independent_value'),90)}"
    if i in J:
        k,log,x,y=J[i];e.update(verdict='merged',into=k,value=f'{x} -> {y} under the edit for {k}',measured='hand');note=f'Same fault as {k}: its correction on disk moves this harness {x} to {y}.'
    e.update({'class':c,'class_mechanism':None,'note':note});e.update({k:z for k,z in o.items() if k!='hand'})
    if e['class'] in decide.MINT: n,d,m=decide.MINT[e['class']];e.update(nearest=n,differs=d,class_mechanism=m)
    if e['verdict']!='merged' and (not r and not hand): prob.append(i)
    if why(f) and why(f)!=['norow'] and e['measured']!='hand' : prob.append(i+':must')
    rows_out.append(e)
MECH={}
for l in open(H+'/work/ded/classes.txt'):
    p=l.rstrip('\n').split(' | ',2)
    if len(p)==3: MECH[p[0]]=p[2]
FI={f['id']:f for f in F}
for e in rows_out:  # auto-note: the measured facts, for a verified finding without a ruling of its own
    if not e['note']:
        i=e['id'];r=R.get(i) or {};a=(L.get(i) or {}).get('base') or {};v=V[i][0]
        src='Taken by hand' if e['measured']=='hand' else 'Scripted re-run'
        p=r.get('perturbed') if r.get('perturbed') not in(None,'') else ('0' if a.get('pert')=='0' else FI[i]['perturbation'].get('observed_value'))
        n=str(r.get('null') or '');e['note']=f"{src}: claimed {str(FI[i]['evidence']['value'])[:60]} {str(FI[i]['evidence']['unit'])[:40]}, got {str(e['value'])[:80]}; the perturbation gives {str(p)[:70]}"+('; the null control holds' if n.startswith('holds') else '')+f". The vote agrees and sets {v.get('severity')}."
PEND=set(open('/root/work/pending.txt').read().split())
for e in rows_out: e['final']=e['id'] not in PEND
for e in rows_out: e['class_mechanism']=e['class_mechanism'] or MECH.get(e['class'])
json.dump(dict(round=13,**{'pass':1},verdicts=rows_out),open(OUT+'/REPORT.json','w'),indent=1,ensure_ascii=False)
if __name__=='__main__':
    C2=collections.defaultdict(collections.Counter)
    for e in rows_out: C2[e['id'].split('-')[0]][e['verdict']]+=1
    for d in 'D2 D16 D0 D8 D12 D17 D1 D9 D4 D10 D14 D7 D11 D13 D6 D5'.split(): print(d,dict(C2[d]))
    print('open',len(prob),' '.join(x for x in prob if not x.startswith(('D5','D6')))[:1500]);print('novalue',[e['id'] for e in rows_out if not e['value']][:60])
    print('medium+',[(e['id'],e['severity']) for e in rows_out if e['severity'] not in('low','none') and e['verdict'] in('verified','weakened')])
