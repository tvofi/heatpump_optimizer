"""ab.py <root> <out.pkl> <k/n>: every golden scenario solved in <root>; the whole result, floats exact, and process CPU of the solve."""
import os,sys
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
root,out,shard=sys.argv[1:4]; k,n=map(int,shard.split("/")); os.chdir(root)
sys.path[:0]=[root+"/tests/hastub",root+"/tests",root]
import dataclasses,pickle,time,logging
import golden
O=sys.modules[type(golden.make(**next(iter(golden.SCENARIOS.values())))["optimizer"]).__module__]
assert O.__file__.startswith(root+"/"),O.__file__
logs=[]
class H(logging.Handler):
    def emit(self,r):
        m=r.getMessage()
        if "completed in" in m: logs.append(m.split("completed in")[0]+m.split("ms:",1)[1])
O._LOGGER.addHandler(H()); O._LOGGER.setLevel(logging.INFO); O._LOGGER.propagate=False
cap=[]; real=O.HeatPumpOptimizer.optimize
def spy(self,**kw):
    t=time.process_time(); r=real(self,**kw); cap.append((r,time.process_time()-t)); return r
O.HeatPumpOptimizer.optimize=spy
res={}
for i,(name,spec) in enumerate(golden.SCENARIOS.items()):
    if i%n!=k: continue
    cap.clear(); logs.clear(); golden.capture(name,dict(spec))
    assert cap and logs,name
    d=[{f.name:repr(getattr(r,f.name)) for f in dataclasses.fields(r) if f.name!="solve_time_ms"} for r,_ in cap]
    res[name]=(d,list(logs),sum(c for _,c in cap)); print(name,round(res[name][2],2),flush=True)
pickle.dump(res,open(out,"wb"))
