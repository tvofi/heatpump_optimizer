"""D6-s1 partB harness: every docs/configuration.md settings-table row against the
production option registry (config_flow._OPTION_FIELDS widgets/defaults, const DEFAULT_*).
Run from worktree root: PYTHONPATH=tests/hastub python3 <this> [--verbose]
Key: the widget config / default the production schema delivers. RESULT mismatches=N"""
import json,re,sys
sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import config_flow as cf, const as C
DOC=sys.argv[sys.argv.index('--doc')+1] if '--doc' in sys.argv else 'docs/configuration.md'
V='--verbose' in sys.argv
S=json.load(open('custom_components/heatpump_optimizer/strings.json'))
conf_of={}
for n in dir(C):
    if n.startswith('CONF_') and isinstance(getattr(C,n),str): conf_of.setdefault(getattr(C,n),n)
def const_default(key):
    n=conf_of.get(key)
    if not n: return None
    d='DEFAULT_'+n[5:]
    return getattr(C,d,None)
class _St:
    def get(self,e): return None
    def async_all(self,*a): return []
class _H:
    states=_St(); config=type('c',(),{'latitude':59.0,'longitude':18.0,'currency':'SEK','units':None})(); data={}
widgets={}
defaults={}
for r in cf._OPTION_FIELDS:
    if r.default is cf._DYNAMIC: continue
    w=r.widget
    if isinstance(w,(cf._ByHass,cf._EntityByHass)): w=w.of(_H(),{})
    widgets.setdefault(r.key,w)
    if isinstance(r.default,cf._Computed): defaults.setdefault(r.key,r.default.of({},_H()))
    if not isinstance(r.default,(cf._Rule,cf._Computed,cf._Suggested,cf._ByHass)):
        defaults.setdefault(r.key,r.default)
for k,w in cf._questionnaire_fields({}).items():
    widgets[str(k)]=w; defaults[str(k)]=k.default() if callable(k.default) else None
def labels(flow,step):
    st=S[flow]['step'].get(step,{})
    out=dict((v,k) for k,v in st.get('data',{}).items())
    for g,sec in st.get('sections',{}).items():
        for k,v in sec.get('data',{}).items(): out.setdefault(v,k)
    return out
CONFIG={'1 · Basics':'user','Scenario savings':'scenario_savings','2 · Optional sensors':'user_sensors',
 'The Quick setup screen':'quick_setup','The Pre-fill from a heat pump device screen':'device_prefill',
 '4 · Temperature settings':'temperature','Describe your building':'building_describe','Your heat pump':'building_extras',
 'Thermal model & optimization':'thermal','Two-zone & solar configuration':'zones',
 '6 · Hot water':'dhw','7 · Weather sensitivity':'weather_sensitivity','Reauthenticate Tibber':'reauth_confirm',
 'The AI setup assistant screen':'assistant_setup','AI setup assistant via an entity':'assistant_setup_ai_task'}
OPT={p.label:p.step for p in cf._OPTION_PAGES}
def norm(s):
    s=re.sub(r'\*|`','',s).strip()
    return s.lower()
def lookup(flow,step,name):
    L=labels(flow,step); n=norm(name)
    for lab,k in L.items():
        if norm(lab)==n: return k
    for lab,k in L.items():
        l2=re.sub(r'\s*\([^)]*\)\s*$','',norm(lab))
        n2=re.sub(r'\s*\([^)]*\)\s*$','',n)
        if l2==n2: return k
    return None
num=r'-?\d+(?:\.\d+)?'
def fnum(s):
    m=re.search(num,s.replace('−','-')); return float(m.group()) if m else None
lines=open(DOC,encoding='utf-8').read().split('\n')
dmm=[0];seen=set();flow=None;step=None;hdr=None;mism=0;checked=0;unmapped=[]
for i,l in enumerate(lines,1):
    if l.startswith('## Changing settings later'): flow='options'
    if l.startswith('## Initial setup'): flow='config'
    if l.startswith('## The hydronic'): flow=None
    m=re.match(r'#{3,4} (.*)',l)
    if m and flow:
        t=m.group(1).strip(); step=None
        if flow=='config':
            for k,v in CONFIG.items():
                if t.startswith(k): step=v
        else: step=OPT.get(t)
        hdr=None; continue
    if not l.startswith('|'): hdr=None if not l.strip() else hdr; continue
    l=re.sub(r'(?<=\d)[ \u2009\u202f](?=\d{3}\b)','',l)
    cells=[c.strip() for c in l.strip().strip('|').split('|')]
    if cells[0]=='Setting': hdr=cells; continue
    if set(cells[0])<=set('-:'): continue
    if not hdr or not step: continue
    key=lookup(flow,step,cells[0])
    if key is None: unmapped.append((i,step,cells[0])); continue
    seen.add((flow,step,key)); row=dict(zip(hdr,cells)); w=widgets.get(key); cfg=getattr(w,'config',{}) if w is not None else {}
    issues=[]
    d=row.get('Default','')
    dv=defaults.get(key)
    if dv is None or isinstance(dv,str) and dv=='' : dv=const_default(key) if dv is None else dv
    dn=fnum(d)
    if isinstance(dv,bool):
        if d.lower().startswith(('on','off')) and (d.lower().startswith('on'))!=dv: issues.append(f'default doc={d!r} code={dv}')
    elif isinstance(dv,(int,float)) and dn is not None and not re.search(r'same|weekday|read from|value in force',d):
        if abs(dn-dv)>1e-9: issues.append(f'default doc={dn} code={dv}')
    rg=row.get('Range') or row.get('Choices / range') or ''
    m2=re.match(r'\s*('+num+r')\s*(?:[^–\d-]*)–\s*('+num+r')',rg.replace('−','-'))
    if m2 and isinstance(cfg,dict) and 'min' in cfg:
        a,b=float(m2.group(1)),float(m2.group(2))
        if abs(a-float(cfg['min']))>1e-9 or abs(b-float(cfg['max']))>1e-9: issues.append(f"range doc={a}-{b} code={cfg['min']}-{cfg['max']}")
        ms=re.search(r'('+num+r')\s*steps',rg)
        if ms:
            st=cfg.get('step')
            if st=='any' or abs(float(ms.group(1))-float(st))>1e-9: issues.append(f"step doc={ms.group(1)} code={st}")
    if type(w).__name__=='EntitySelector' and '--domains' in sys.argv:
        code=set(d for f in cfg.get('filter',[]) for d in f.get('domain',[]))
        txt=rg.replace('binary sensor','binary_sensor')
        docd=set(re.findall(r'\b(sensor|number|input_number|switch|input_boolean|climate|binary_sensor|select|input_select|water_heater|calendar|person|device_tracker|text|input_text)\b',txt))
        extra=docd-code
        if extra: dmm[0]+=1; issues.append(f'domains doc-only={sorted(extra)} code={sorted(code)}')
    checked+=1
    if issues: mism+=1; print(f'L{i}\t{step}.{key}\t'+'; '.join(issues))
    elif V: print(f'ok L{i}\t{step}.{key}\tdefault={dv}\t{cfg.get("min","")}-{cfg.get("max","")}/{cfg.get("step","")}')
for u in unmapped: print('UNMAPPED',*u,sep='\t')
if '--coverage' in sys.argv:
    miss=[(r.step,r.key) for r in cf._OPTION_FIELDS if r.default is not cf._DYNAMIC and ('options',r.step,r.key) not in seen]
    for m in miss: print('UNDOCUMENTED',*m,sep='\t')
    print('RESULT undocumented_option_fields=%d'%len(miss))
    cm=[]
    for st in set(CONFIG.values()):
        for k in S['config']['step'].get(st,{}).get('data',{}):
            if ('config',st,k) not in seen: cm.append((st,k))
        for g,sec in S['config']['step'].get(st,{}).get('sections',{}).items():
            for k in sec.get('data',{}):
                if ('config',st,k) not in seen: cm.append((st,k))
    for m in cm: print('UNDOCUMENTED_CONFIG',*m,sep='\t')
print(f'RESULT rows_checked={checked} unmapped={len(unmapped)} mismatches={mism}'+(f' domain_mismatches={dmm[0]}' if '--domains' in sys.argv else ''))
