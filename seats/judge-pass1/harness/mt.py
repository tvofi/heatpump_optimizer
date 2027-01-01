# cross-perturbation runner: mt.py <specfile.json> [name...]
# a spec {name, edits:[[file,old,new]|["@",file,func,code]], runs:[id,...]}: hard-linked tree copy, the one edit on disk, every member's own base command in it
import json,os,sys,subprocess,shutil,re,ast,time
from concurrent.futures import ThreadPoolExecutor
H=os.environ['HOME'];sys.path.insert(0,H+'/work')
F={f['id']:f for f in json.load(open(H+'/FINDINGS.json'))}
B=H+'/work/base';OUT=H+'/work/mt';os.makedirs(OUT,exist_ok=True)
def sub(c):
    H=os.environ['HOME']
    c=c.replace('<plan.json>','/tmp/judgepd/plandata.json').replace('$TMPDIR/plandata.json','/tmp/judgepd/plandata.json').replace('<pwlane>','/opt/node22/lib').replace('$HOME/pwlane','/opt/node22/lib').replace('<git checkout>','$REPO').replace('<git repo>','$REPO').replace('<repo>','$REPO').replace('<jinja2+pyyaml>',H+'/work/jj').replace('HPO_PY=<python>','HPO_PY='+H+'/venv-ci/bin/python3')
    return re.sub(r'PLAYWRIGHT_BROWSERS_PATH=\S+ ','',c)
def put(p,t):
    os.unlink(p);open(p,'w').write(t)
def tree(s):
    d=f"{OUT}/{s['name']}.tree";shutil.rmtree(d,ignore_errors=True);subprocess.run(['cp','-al',B,d],check=True)
    for e in s['edits']:
        if e[0]=='js+': put(f'{d}/{e[1]}',open(f'{d}/{e[1]}').read()+e[2])
        elif e[0]=='+':
            p=f'{d}/{e[1]}';put(p,open(p).read()+e[2]);ast.parse(open(p).read())
        elif e[0]=='patch':
            pt=open(f'{d}/{e[1]}').read()
            for q in set(re.findall(r'^\+\+\+ b/(\S+)',pt,re.M)):
                if os.path.exists(f'{d}/{q}'): put(f'{d}/{q}',open(f'{d}/{q}').read())
            r=subprocess.run(['patch','-p1','--no-backup-if-mismatch','-i',e[1]],cwd=d,capture_output=True,text=True);assert r.returncode==0,r.stdout[-200:]+r.stderr
        elif e[0]=='@':
            p=f'{d}/{e[1]}';t=open(p).read();fn=next(n for n in ast.walk(ast.parse(t)) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==e[2])
            b=fn.body;k=1 if isinstance(b[0],ast.Expr) and isinstance(getattr(b[0],'value',None),ast.Constant) and len(b)>1 else 0
            L=t.splitlines(True);at=b[k].lineno-1;ind=' '*b[k].col_offset
            L[at:at]=[ind+x+'\n' for x in e[3].split('\n')];put(p,''.join(L));ast.parse(''.join(L))
        else:
            p=f'{d}/{e[0]}';t=open(p).read();assert t.count(e[1])>=1,(s['name'],e[0],t.count(e[1]));put(p,t.replace(e[1],e[2]))
            if p.endswith('.py'): ast.parse(open(p).read())
    return d
def run(a):
    s,d,i=a;L=f"{OUT}/{s['name']}.{i}.log"  # RESUME: a finished log is kept
    if os.path.exists(L) and 'JUDGE rc=0' in open(L).read(): return f"## {s['name']} {i} kept"
    c=sub(re.sub(r'\s*\[--[^\]]*\]','',F[i]['evidence']['command']))
    env=dict(os.environ,REPO=d,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PATH=H+'/venv-ci/bin:'+os.environ['PATH'],TMPDIR=subprocess.check_output(['mktemp','-d'],text=True).strip())
    env['HPO_PLANDATA']='/tmp/judgepd/plandata.json';t0=time.time()
    r=subprocess.run(['bash','-c',c],cwd=d,env=env,capture_output=True,text=True,errors='replace')
    t=r.stdout+r.stderr;open(f"{OUT}/{s['name']}.{i}.log",'w').write(f"# {c}\n# edits {s['edits']}\n{t}\nJUDGE rc={r.returncode} secs={time.time()-t0:.0f} load1={os.getloadavg()[0]:.2f}\n")
    res=[x[7:] for x in t.splitlines() if x.startswith('RESULT') and not re.search('load1|swapins|thread_factor',x)] or t.splitlines()[-3:]
    return f"## {s['name']} {i} want {F[i]['evidence']['value']} rc={r.returncode}\n   "+' ; '.join(x[:110] for x in res)[:900]
specs=json.load(open(sys.argv[1]));only=sys.argv[2:]
J=[]
for s in specs:
    if only and s['name'] not in only: continue
    if all(os.path.exists(f"{OUT}/{s['name']}.{i}.log") and 'JUDGE rc=0' in open(f"{OUT}/{s['name']}.{i}.log").read() for i in s['runs']): continue
    try: d=tree(s)
    except Exception as ex: print('EDIT-FAIL',s['name'],repr(ex)[:200]);continue
    J+=[(s,d,i) for i in s['runs']]
with ThreadPoolExecutor(1) as ex:
    for o in ex.map(run,J): print(o,flush=True)
