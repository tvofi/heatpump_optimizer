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
name,_,l=case.partition("@"); how=None
if case.startswith("#"):
    sys.path.insert(0,os.path.expanduser("~/h")); from houses import H
    two,dhw,cfg,st,how=H[case[1:]]; spec=dict(two_zone=two,dhw=dhw,config_overrides=cfg,state_overrides=st)
else:
    spec=dict(golden.SCENARIOS[name])
if l: spec["config_overrides"]={**spec["config_overrides"],"buffer_tank_volume":float(l)}

b=golden.make(**spec)
more={}
if how:
    from dataclasses import replace as _r
    from heatpump_optimizer import cop_law, emitters as em
    from heatpump_optimizer.valve_store import SecondSource
    q=b["optimizer"].model
    if how=="map": q.params.cop_map=cop_law.CopMap((-15.0,-5.0,2.0,7.0,15.0),(30.0,40.0,50.0,60.0),((2.9,3.4,3.9,4.6,5.4),(2.3,2.8,3.2,3.8,4.4),(1.8,2.2,2.6,3.0,3.5),(1.4,1.7,2.0,2.4,2.8)),False)
    if how=="bend": q.params=_r(q.params,upper_floor_emitter="radiators",zone_emitters=(("upper",(em.Emitter("fan_convectors"),em.Emitter("radiators"))),),emitter_evidence=1.0)
    if how=="groups":
        src=open(os.path.expanduser("~/h/kinds.py")).read(); ns={}
        exec("import dataclasses\nfrom dataclasses import replace\nfrom heatpump_optimizer.zone_groups import legacy_zone_groups\n"+src[src.index("def groups("):src.index("KINDS=")],ns); q.params=_r(q.params,zone_groups=ns["groups"](q.params,3))
        from heatpump_optimizer.zone_solver import ZoneComfort
        o=b["optimizer"]; o.config=_r(o.config,zones=tuple(ZoneComfort(g.group_id,min_c=20.0,day_c=21.0,night_c=20.5) for g in q.params.zone_groups))
    if how=="source":
        q.params.second_source=True; n_=len(b["outdoor"]); more=dict(second_source=SecondSource(capacity_kw=np.full(n_,3.0),hold_temp_c=None,design_spread_k=5.0),source_cost=np.full(n_,1.2))
for e in filter(None,os.environ.get("EDIT","").split(",")):
    k,_,v=e.partition("="); q=b["optimizer"].model.params; assert hasattr(q,k)
    from heatpump_optimizer import cop_law
    setattr(q,k,cop_law.CopMap((-15.0,-5.0,2.0,7.0,15.0),(30.0,40.0,50.0,60.0),((2.9,3.4,3.9,4.6,5.4),(2.3,2.8,3.2,3.8,4.4),(1.8,2.2,2.6,3.0,3.5),(1.4,1.7,2.0,2.4,2.8)),False) if k=="cop_map" else v if k in("tank_coupling","pump_inlet") else float(v))
inp=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=golden.START,**more)
pts=collections.Counter(); runs=[]; rows=collections.Counter(); sims=[0,0.0]; inner=[]; lost=[0.0]; nsub=[0]
fused,scoped,sub,sim=om._fused_value_and_gradient,om._scoped_minimize,zp.nzone_substeps,zp.simulate_nzone
def hf(*a):
    f=fused(*a)
    def one(x,*r): pts[np.asarray(x).tobytes()]+=1; return f(x,*r)
    return one
def hs(*a,**k):
    n=sum(pts.values()); r=scoped(*a,**k); runs.append(sum(pts.values())-n); return r
def hn(*a,**k): n=sub(*a,**k); nsub[0]=max(nsub[0],n); return n
def hsim(m,s,ph,w,shape,*a,**k):
    if sims[0]%30==0:
        t=time.process_time(); inner.append(reference_solve()[1]); lost[0]+=time.process_time()-t
    t=time.process_time(); r=sim(m,s,ph,w,shape,*a,**k); sims[0]+=1; sims[1]+=time.process_time()-t; rows[shape[0]]+=1; return r
om._fused_value_and_gradient,om._scoped_minimize,zp.nzone_substeps=hf,hs,hn
zp.simulate_nzone=hsim
if hasattr(tm,"simulate_nzone"): tm.simulate_nzone=hsim
import resource
if os.environ.get("BUDGET"): inp=dataclasses.replace(inp,limits=dataclasses.replace(inp.limits,work_budget=float(os.environ["BUDGET"])))
reference_solve(); ref=[reference_solve()[1] for _ in range(5)]
m0=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss; t,w=time.process_time(),time.time(); r=b["optimizer"].optimize(inputs=inp); cpu,wall=time.process_time()-t-lost[0],time.time()-w; mem=(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss-m0)/1024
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
res=dict(case=case,edit=os.environ.get('EDIT',''),mem_mb=round(mem,1),peak_mb=round(m0/1024+mem),tree=os.path.basename(tree),cpu=round(cpu,2),pi=round(5*cpu,1),wall=round(wall,1),ref_ms=round(float(np.mean(inner)),2),ref_out=round(float(np.median(ref)),2),grads=g,unique=len(pts),runs=runs,ms_grad=round(1e3*cpu/max(g,1),2),sim_calls=sims[0],sim_cpu=round(sims[1],2),top_rows=rows.most_common(5),n_sub=nsub[0],digest=d.hexdigest()[:16],fields=fd)
json.dump(res,open(out,"w")); print(json.dumps({k:v for k,v in res.items() if k!='fields'}))
