"""The survivors against the other changed scripts. usage: mut2.py <tree> <name>"""
import os,pathlib,subprocess,sys,time,re
tree=pathlib.Path(sys.argv[1]); name=sys.argv[2]; src=open(os.path.expanduser("~/p/mut.py")).read()
ns={}; exec("M="+src.split("\nM=",1)[1].split("\nenv=",1)[0],ns); P=tree/"custom_components/heatpump_optimizer"
env=dict(os.environ,PYTHONPATH="tests/hastub",PYTHONUNBUFFERED="1",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
if name!="clean":
    _,f,a,b=next(m for m in ns["M"] if m[0]==name); s=(P/f).read_text(); assert s.count(a)==1; (P/f).write_text(s.replace(a,b))
for t in ("features_model","features"):
    t0=time.time(); bad=None; r=subprocess.Popen([sys.executable,f"tests/{t}.py"],cwd=tree,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    for l in r.stdout:
        if l.startswith("  FAIL"): bad=l.strip()[:170]; r.kill(); break
    r.wait(); print(name,t,"KILLED" if bad else f"rc {r.returncode}",round(time.time()-t0),"s",bad or "",flush=True)
    if bad: break
