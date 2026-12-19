"""Per-unit D6 check of da.json (chunk c_da_01) against en.json and the code.
Run from the worktree root: PYTHONPATH=tests/hastub:. python3 <this> <scratchpad>
Writes tmp_c_da_01/checks.json: per unit {kind, checks, flags}."""
import json,re,sys,collections,glob,yaml
S=sys.argv[1]; T=S+'/tmp_c_da_01'
m=json.load(open(T+'/map.json')); F=json.load(open(T+'/fields.json'))
ids=[l.split('\t')[0] for l in open(S+'/ledger/c_da_01')]
P='custom_components/heatpump_optimizer/'
code=''.join(open(f).read() for f in glob.glob(P+'*.py'))
card=open(P+'www/heatpump-optimizer-card.js').read()
svcpy=open(P+'services.py').read()
svcy=yaml.safe_load(open(P+'services.yaml'))
from custom_components.heatpump_optimizer import services as _sv
admin=set(getattr(_sv,n) for n in re.findall(r'async_register_admin_service\(\s*hass,\s*DOMAIN,\s*(\w+)',svcpy))
def leaves(v,path=()):
    if isinstance(v,dict):
        for k,x in v.items(): yield from leaves(x,path+(k,))
    elif isinstance(v,str): yield path,v
da=dict(('/'.join(p),v) for p,v in leaves(json.load(open(P+'translations/da.json'))))
en=dict(('/'.join(p),v) for p,v in leaves(json.load(open(P+'translations/en.json'))))
davals=set(v.strip() for v in da.values())
NUM=re.compile(r'(?<![\w.{])[-−]?\d+(?:[.,]\d+)?(?![\w}])')
def nums(t): return collections.Counter(x.replace('−','-').replace(',','.') for x in NUM.findall(t.replace('−','-')))
UNIT={'°C':r'°C','K':r'\bK\b','kW':r'\bkW\b','kWh':r'\bkWh\b','%':r'%','Hz':r'\bHz\b','W':r'\bW\b','m²':r'm²|m2\b','L':r'\bL\b|\bliter|\blitre'}
UNITW={'min':(r'\bminut',r'\bminute|\bmin\b'),'h':(r'\btime(r|n)?\b|\btimers\b',r'\bhours?\b'),'d':(r'\bdag(e|en|s)?\b|\bdøgn',r'\bdays?\b'),'s':(r'\bsekund',r'\bseconds?\b'),'wk':(r'\buge',r'\bweeks?\b')}
def units(t,lang):
    c={}
    for k,r in UNIT.items(): c[k]=len(re.findall(r,t))
    for k,(rd,re_) in UNITW.items(): c[k]=len(re.findall(rd if lang=='da' else re_,t,re.I))
    return c
PH=re.compile(r'\{(\w+)\}')
CODE=re.compile(r'`([^`]+)`|\b([a-z]+_[a-z0-9_]+)\b')
LABELKEYS=('name','title')
out={}
for u in ids:
    p,i,n,ne,d,e=m[u]; parts=p.split('/')
    ent=en.get(p,'')
    rec={'path':p,'da':d,'en':e,'flags':[],'checks':[]}
    is_label = parts[-1] in LABELKEYS or (len(parts)>=2 and parts[-2] in ('data','state','options','menu_options')) or parts[-1] in ('unit_of_measurement',)
    hasnum=bool(NUM.search(d)); 
    ud=units(d,'da'); ue=units(e,'en')
    hasunit=any(ud.values())
    if is_label and not hasnum and not hasunit and not PH.search(d):
        rec['kind']='no-claim'; out[u]=rec; continue
    rec['kind']='claim'
    # 1 number parity
    nd,ne_=nums(d),nums(e)
    if n!=ne: ne_=nums(ent); 
    if nd!=ne_ and not (n!=ne and all(ne_[k]>=v for k,v in nd.items())):
        rec['flags'].append(f'nums da={dict(nd)} en={dict(ne_)}')
    rec['checks'].append('nums=' + ('eq' if nd==ne_ or n!=ne else 'ne'))
    # 2 unit parity (only when sentence-aligned)
    if n==ne:
        diffu={k:(ud[k],ue[k]) for k in ud if ud[k]!=ue[k] and k not in ('L','W','wk','d','h','s','min')}
        if diffu: rec['flags'].append(f'units {diffu}')
        # time words: only flag when one side has it and other zero
        tw={k:(ud[k],ue[k]) for k in ('min','h','d','s','wk') if (ud[k]==0)!=(ue[k]==0)}
        if tw: rec['flags'].append(f'timeunits {tw}')
    # 3 placeholders
    if set(PH.findall(d))!=set(PH.findall(e if n==ne else ent)) and (n==ne or not set(PH.findall(d))<=set(PH.findall(ent))):
        rec['flags'].append(f'placeholders da={PH.findall(d)} en={PH.findall(e)}')
    # 4 code tokens (option values, field names) kept
    if n==ne:
        toks=set(a or b for a,b in CODE.findall(e))
        miss=[t for t in toks if t not in d]
        if miss: rec['flags'].append(f'codetokens missing {miss}')
    # 5 quoted labels resolve
    for q in re.findall(r'["“„»]([^"“”„«»]{3,80})["”“«]',d):
        if q.strip() not in davals and q.strip() not in e and not re.search(r'\d',q):
            rec['flags'].append(f'quote {q!r} not a da label')
    # 6 field facts
    key=None
    if len(parts)>=2 and parts[-2] in ('data','data_description'): key=parts[-1]
    if key and key in F:
        fs=F[key]; f=[x for x in fs if x['step']==parts[2]] if len(parts)>2 else fs
        f=(f or fs)[0]
        rec['checks'].append(f"field {key}: default={f['default']}/{f['ecdefault']} range=[{f['min']},{f['max']}] unit={f['unit']} req={f['required']}")
        low=d.lower()
        if re.search(r'slået til som standard|til som standard',low) and f['ecdefault'] is not True and f['default'] is not True: rec['flags'].append('says default on')
        if re.search(r'slået fra som standard|fra som standard',low) and (f['ecdefault'] is True or f['default'] is True): rec['flags'].append('says default off')
        if re.fullmatch(r'valgfri(t|e)?\.?',d.strip().lower()) and f['required']: rec['flags'].append('says optional but required')
        if f['unit'] and parts[-2]=='data' and '(' in d:
            um=re.search(r'\(([^()]*)\)\s*$',d)
            if um and um.group(1) not in ('valgfri','valgfrit') and f['unit'] not in um.group(1) and um.group(1).replace('°F','') :
                rec['flags'].append(f"label unit {um.group(1)} vs selector {f['unit']}")
        # standard/default numbers
        sm=re.search(r'[Ss]tandard(?:værdien)? (?:er )?(-?\d+(?:[.,]\d+)?)',d)
        if sm:
            v=float(sm.group(1).replace(',','.')); dv=f['ecdefault'] if isinstance(f['ecdefault'],(int,float)) else f['default']
            rec['checks'].append(f'stated default {v} code {dv}')
            if isinstance(dv,(int,float)) and not isinstance(dv,bool) and abs(v-dv)>1e-9: rec['flags'].append(f'default {v} != code {dv}')
    # 7 admin
    if 'administrator' in d.lower() and parts[0]=='services':
        ok = parts[1] in admin
        rec['checks'].append(f'admin-registered={ok}')
        if not ok: rec['flags'].append('admin claim but not admin service')
    # 8 numbers exist in code
    miss=[x for x in nd if x.lstrip('-') not in ('0','1','2') and not re.search(r'(?<![\w.])'+re.escape(x.lstrip('-'))+r'(?:\.0)?(?![\w])',code+card)]
    if miss: rec['flags'].append(f'number not a literal in code {miss}')
    rec['checks'].append('numbers-in-code ok' if not miss else 'numbers-in-code miss')
    out[u]=rec
json.dump(out,open(T+'/checks.json','w'),ensure_ascii=False,indent=0)
c=collections.Counter(r['kind'] for r in out.values()); fl=sum(1 for r in out.values() if r['flags'])
print(c, 'flagged',fl)
