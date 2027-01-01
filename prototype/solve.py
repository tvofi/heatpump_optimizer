"""One full solve per golden house: CPU, gradients, sub-steps, steps walked, plan digest. usage: solve.py <tree> <case> [<prototype module>]"""
import os,sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
tree,case=sys.argv[1:3]
os.chdir(tree); sys.path[:0]=[tree+"/tests/hastub",tree+"/custom_components",tree+"/tests"]
import json,time,hashlib,statistics,contextlib,io
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import golden
    from profiles import solve_inputs
    from stress import reference_solve
    from heatpump_optimizer import optimizer as om, zone_physics as zp
def build(case):
    name,_,l=case.partition("@")
    spec=dict(golden.SCENARIOS[name])
    if l: spec["config_overrides"]={**spec["config_overrides"],"buffer_tank_volume":float(l)}
    return golden.make(**spec)
if __name__=="__main__":
    if len(sys.argv)>3:
        sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); __import__(sys.argv[3]).install()
    c={"grads":0,"runs":0,"n_sub":0}
    fused,scoped,sub=om._fused_value_and_gradient,om._scoped_minimize,zp.nzone_substeps
    def hf(*a):
        f=fused(*a)
        def one(x,*b): c["grads"]+=1; return f(x,*b)
        return one
    def hs(*a,**k): c["runs"]+=1; return scoped(*a,**k)
    def hn(*a,**k):
        n=sub(*a,**k); c["n_sub"]=max(c["n_sub"],n); return n
    om._fused_value_and_gradient,om._scoped_minimize,zp.nzone_substeps=hf,hs,hn
    b=build(case)
    inp=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=golden.START)
    reference_solve(); ref=[reference_solve()[1] for _ in range(4)]
    t=time.process_time(); r=b["optimizer"].optimize(inputs=inp); cpu=time.process_time()-t
    ref=statistics.median(ref+[reference_solve()[1] for _ in range(4)])
    d=hashlib.sha256()
    import dataclasses
    for f in dataclasses.fields(r):
        v=getattr(r,f.name)
        if isinstance(v,np.ndarray): d.update(f.name.encode()+v.tobytes())
        elif isinstance(v,(float,int,str)): d.update(f"{f.name}={v!r}".encode())
    p=b["model"].params if "model" in b else b["optimizer"].model.params
    print(json.dumps({"case":case,"cpu_s":round(cpu,2),"pi_s":round(5*cpu,1),"over_ref":round(cpu*1e3/ref,2),"ms_grad":round(cpu*1e3/max(1,c["grads"]),2),"zones":len(p.zones),"stat":dict(__import__("fast").STAT) if len(sys.argv)>3 else None,"digest":d.hexdigest()[:12],**c}))
