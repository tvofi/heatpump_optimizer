import re,os,json,sys,subprocess
paths=open(sys.argv[1]).read().split()
m=json.load(open(sys.argv[2]))
# invokers: workflows (non-instrument-self-tests usage), prepr.sh, hooks
def read(p):
    try: return open(p,errors='replace').read()
    except: return ''
wfs={f'.github/workflows/{f}':read(f'.github/workflows/{f}') for f in os.listdir('.github/workflows')}
gov=wfs['.github/workflows/governance.yml']
# strip instrument-self-tests job from governance for "other" usage
i=gov.find('\n  instrument-self-tests:'); j=gov.find('\n  env-matrix:')
wfs_other=dict(wfs); wfs_other['.github/workflows/governance.yml']=gov[:i]+gov[j:]
prepr=read('tools/pr/prepr.sh')
hooks={f'.claude/hooks/{f}':read(f'.claude/hooks/{f}') for f in os.listdir('.claude/hooks')}
rows=[]
for p in paths:
    ext=p.rsplit('.',1)[-1] if '.' in os.path.basename(p) else 'exe'
    src=read(p); base=os.path.basename(p)
    script = ext in ('py','sh','exe')
    st = bool(re.search(r'--self-test|self_test|selftest',src)) if script else False
    stflag = '--self-test' in src
    refuse = bool(re.search(r'sys\.exit\(\s*[1-9]|SystemExit\(\s*[1-9]|exit [1-9]|return [1-9]\b|sys\.exit\((rc|code|status|fail|bad|1 if|0 if|int\()|raise SystemExit\(|sys\.exit\(main|SystemExit\(main|die\b|fail\(',src)) if script else False
    inv=[]
    pat=re.compile(r'(?<![\w.-])'+re.escape(base)+r'(?![\w.-])')
    for f,t in wfs_other.items():
        if pat.search(t) and ('audit/seat/'+base in t or base in t): inv.append(f.split('/')[-1])
    if pat.search(prepr): inv.append('prepr.sh')
    for f,t in hooks.items():
        if pat.search(t): inv.append(f.split('/')[-1])
    rows.append(dict(path=p,ext=ext,selftest=stflag,refuse=refuse,steps=m[p]['steps'],gated=m[p]['gated'],invokers=inv))
json.dump(rows,open(sys.argv[3],'w'),indent=0)
import collections
c=collections.Counter((r['ext'] in('py','sh','exe'),r['refuse'],r['selftest'],bool(r['gated'])) for r in rows)
for k,v in sorted(c.items()): print(k,v)
