import json,subprocess as sp,os,glob,shutil,sys,time
SRC='REPO'; E='BOX/eq/'; NEW=sp.run(['git','rev-parse','handoff-wip/r13-ci-time-2'],cwd=SRC,capture_output=True,text=True).stdout.strip()
T=json.load(open('BOX/rv/scripts.json'))
HEADS=[('7c9b851d86','51867148245',['tests/features_cycle.py']),('56484e2df4','52154949183',[]),('7444da3276','52728422206',['tests/doc_claims.py','tests/features_model.py'])]
def sh(c,cwd,log=None,env=None):
    p=sp.run(c,shell=True,cwd=cwd,capture_output=True,text=True,env={**os.environ,**(env or{})})
    if log: open(log,'w').write(p.stdout+p.stderr)
    return p
ONLY=sys.argv[1:2]; REC='--norec' not in sys.argv
for h,run,must in [x for x in HEADS if not ONLY or x[0]==ONLY[0]]:
    w=f'{E}wt-{h}'; o=f'{E}{h}/'; (shutil.rmtree(o,ignore_errors=True),os.makedirs(o)) if REC else None
    if not os.path.isdir(w): sp.run(['git','worktree','add','-q','--detach',w,h],cwd=SRC,check=True)
    if REC: sh(f'git checkout -q {NEW} -- tests/closure.py tests/derive_closures.sh && git commit -qm overlay',w)
    d=T[run]['closures']; ros=[s for s,v in d.items() if (v<=(75 if h!='56484e2df4' else 600) or s in must) and os.path.exists(f'{w}/{s}')]
    if 'tests/dst_checks.py' in ros: ros.remove('tests/dst_checks.py')
    open(o+'roster','w').write('\n'.join(ros)+'\n'); tree=sh('git rev-parse HEAD^{tree}',w).stdout.strip()
    env={'GOLDEN_REF':sh('git rev-parse HEAD~2',w).stdout.strip(),'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','DERIVE_LANES':'3','PYTHONPATH':'tests/hastub'}
    D=f'./tests/derive_closures.sh --scripts-from {o}roster --record-only'
    t=time.time()
    for a in('wholeA','wholeB') if REC else(): r=sh(f'{D} --out-dir {o}{a}',w,o+a+'.log',env); print(h,a,'rc',r.returncode,round(time.time()-t),'s',len(ros),'scripts',flush=True)
    for k in(1,2) if REC else(): r=sh(f'{D} --shard {k}/2 --out-dir {o}in/closures-shard-{k}',w,f'{o}s{k}.log',env); print(h,'shard',k,'rc',r.returncode,flush=True)
    shutil.rmtree(o+'joined',ignore_errors=True)
    j=sh(f'python3 tests/closure.py shard-join --scripts-from {o}roster --tree {tree} --of 2 --in-dir {o}in --out-dir {o}joined',w,o+'join.log'); print(h,'join rc',j.returncode,(j.stdout+j.stderr).strip()[-200:],flush=True)
    out={}; OWN='git checkout -q HEAD~1 -- tests/closure.py && '
    for a in('wholeA','wholeB','joined'):
        c=sh(OWN+f'python3 -u tests/closure.py check --in-dir {o}{a} --partial',w,o+a+'.check',{'PYTHONPATH':'tests/hastub'})
        shutil.copytree(w+'/tests',o+'t-'+a,dirs_exist_ok=True,ignore=shutil.ignore_patterns('golden','__pycache__')) if 0 else None
        m=sh(OWN+f'python3 tests/closure.py merge --partial --allow-failures --in-dir {o}{a}',w,o+a+'.merge',{'PYTHONPATH':'tests/hastub'})
        out[a]=(c.returncode,c.stdout+c.stderr,m.returncode,open(w+'/tests/closures.json').read()); sh('git checkout -q HEAD -- tests',w)
        R={os.path.basename(f):json.load(open(f)) for f in glob.glob(o+a+'/*.json') if 'receipt' not in f}; out[a]+=({k:(sorted(v['files']),sorted(v.get('inert_reads',[])),v['rc']) for k,v in R.items()},)
    for a,b in(('wholeA','wholeB'),('wholeA','joined')):
        x,y=out[a],out[b]; print(h,a,'vs',b,'| check rc',x[0],y[0],'same text',x[1]==y[1],'| merge rc',x[2],y[2],'closures.json bytes same',x[3]==y[3],'| differing recordings',[k for k in x[4] if x[4][k]!=y[4].get(k)],'| UNDER-SCOPED lines',x[1].count('UNDER-SCOPED:'),y[1].count('UNDER-SCOPED:'),'last',x[1].strip()[-90:].replace(chr(10),' '),'| failing',[k for k,v in x[4].items() if v[2]],flush=True)
print('ALL DONE',flush=True)
