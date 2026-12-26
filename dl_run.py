"""dl_run.py <driver> <tree> <out.jsonl> plant...: the driver's own run(), on a copied tree; every FAIL name whole"""
import importlib.util,sys,pathlib,json,io,contextlib,time,subprocess
d,t,out,*names=sys.argv[1:]
s=importlib.util.spec_from_file_location('m',d); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); m.ROOT=pathlib.Path(t)
real=subprocess.run; hold={}
def spy(*a,**k):
    r=real(*a,**k); hold['out']=r.stdout+r.stderr; return r
m.subprocess.run=spy
for n in names:
    t0=time.time(); hold.clear()
    with contextlib.redirect_stdout(io.StringIO()): _,rc,f=m.run(n,[] if n=='NULL' else m.PLANTS[n])
    L=hold.get('out','').splitlines()
    rec=dict(plant=n,rc=rc,fails=f,names=[(l.strip()[5:].strip().split('  [')[0],l.strip()[-260:]) for l in L if l.startswith('  FAIL')],s=round(time.time()-t0)); rec['tail']=[] if f or not rc else L[-12:]
    open(out,'a').write(json.dumps(rec)+'\n'); print(n,rc,f,rec['s'],[x[0][:110] for x in rec['names']],flush=True)
