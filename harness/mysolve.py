"""Reviewer's own harness: mysolve.py <tree> <case[@litres]> <out.json>. One whole solve; CPU, wall, gradient count, repeated points, sub-steps and a digest of every plan field."""
import os,sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
tree,case,out=sys.argv[1:4]
os.chdir(tree); sys.path[:0]=[tree+"/tests/hastub",tree+"/custom_components",tree+"/tests"]
import json,time,hashlib,dataclasses,contextlib,io,collections
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import golden
    from profiles import solve_inputs
    from stress import reference_solve
    from heatpump_optimizer import optimizer as om, zone_physics as zp, thermal_model as tm
if os.environ.get("ROWS"):
    from heatpump_optimizer import lockstep; lockstep.MAX_BATCH_ROWS=int(os.environ["ROWS"])
if os.environ.get('SPAN'): zp._SPAN_STEPS=int(os.environ['SPAN'])
name,_,l=case.partition("@")
spec=dict(golden.SCENARIOS[name])
if l: spec["config_overrides"]={**spec["config_overrides"],"buffer_tank_volume":float(l)}
if os.environ.get("LANES"): om.run_sequentially=om.run_in_order; exec(open(os.path.expanduser("~/rv/beside.py")).read())  # the starts side by side, one batch for all
b=golden.make(**spec)
inp=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=golden.START)
pts=collections.Counter(); runs=[]; rows=collections.Counter(); sims=[0,0.0]; nsub=[0]
fused,scoped,sub,sim=om._fused_value_and_gradient,om._scoped_minimize,zp.nzone_substeps,zp.simulate_nzone
def hf(*a):
    f=fused(*a)
    def one(x,*r): pts[np.asarray(x).tobytes()]+=1; return f(x,*r)
    return one
def hs(*a,**k):
    n=sum(pts.values()); r=scoped(*a,**k); runs.append(sum(pts.values())-n); return r
def hn(*a,**k): n=sub(*a,**k); nsub[0]=max(nsub[0],n); return n
def hsim(m,s,ph,w,shape,*a,**k):
    t=time.process_time(); r=sim(m,s,ph,w,shape,*a,**k); sims[0]+=1; sims[1]+=time.process_time()-t; rows[shape[0]]+=1; return r
om._fused_value_and_gradient,om._scoped_minimize,zp.nzone_substeps=hf,hs,hn
zp.simulate_nzone=hsim
if hasattr(tm,"simulate_nzone"): tm.simulate_nzone=hsim
import resource; reference_solve(); ref=[reference_solve()[1] for _ in range(5)]
m0=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss; t,w=time.process_time(),time.time(); r=b["optimizer"].optimize(inputs=inp); cpu,wall=time.process_time()-t,time.time()-w; mem=(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss-m0)/1024
ref+=[reference_solve()[1] for _ in range(5)]
CLOCK=("solve_time_ms",)
def enc(v,h):
    if isinstance(v,np.ndarray):
        h.update(str((v.dtype,v.shape)).encode())
        if v.dtype==object: [enc(x,h) for x in v.ravel()]
        else: h.update(v.tobytes())
    elif isinstance(v,(list,tuple)): h.update(f"[{len(v)}".encode()); [enc(x,h) for x in v]
    elif isinstance(v,dict): h.update(f"{{{len(v)}".encode()); [(h.update(repr(k).encode()),enc(x,h)) for k,x in v.items()]
    elif dataclasses.is_dataclass(v): [(h.update(f.name.encode()),enc(getattr(v,f.name),h)) for f in dataclasses.fields(v)]
    else: h.update(repr(v).encode())
fd={}
for f in dataclasses.fields(r):
    if f.name in CLOCK: continue
    h=hashlib.sha256(); enc(getattr(r,f.name),h); fd[f.name]=h.hexdigest()[:10]
d=hashlib.sha256(json.dumps(fd).encode())
g=sum(pts.values())
res=dict(case=case,mem_mb=round(mem,1),peak_mb=round(m0/1024+mem),tree=os.path.basename(tree),cpu=round(cpu,2),pi=round(5*cpu,1),wall=round(wall,1),ref_ms=round(float(np.median(ref)),2),grads=g,unique=len(pts),runs=runs,ms_grad=round(1e3*cpu/max(g,1),2),sim_calls=sims[0],sim_cpu=round(sims[1],2),top_rows=rows.most_common(5),n_sub=nsub[0],digest=d.hexdigest()[:16],fields=fd)
json.dump(res,open(out,"w")); print(json.dumps({k:v for k,v in res.items() if k!='fields'}))
