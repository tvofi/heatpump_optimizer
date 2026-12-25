"""setups.py TREE OUT BUDGET SHARD/N : the stress sweep's installs (no combi store) under a budget; same columns as run.py."""
import hashlib, json, os, sys, time
tree, outf, budget, shard = sys.argv[1:5]; outf=os.path.abspath(outf)
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
os.chdir(tree); sys.argv=["x"]; sys.path[:0]=["tests","tests/hastub","custom_components"]
import numpy as np, stress
from heatpump_optimizer import optimizer as O
try: from heatpump_optimizer import work
except ImportError: work=None
from heatpump_optimizer.thermal_model import ThermalModel as Model
LAST={}; st,opt=Model.simulate_dhw_step,O.HeatPumpOptimizer.optimize
if work:
    q=1/work.TANK_STEPS_PER_UNIT
    def step(self,*a,**k):
        work.current().spent+=q
        return st(self,*a,**k)
    Model.simulate_dhw_step=step
def optimize(self,*a,**k):
    if work: self.work_budget=None if budget=="none" else float(budget)
    t=time.process_time(); r=opt(self,*a,**k); t=time.process_time()-t
    d=r.dhw_power_schedule
    LAST.update(cpu=round(t,2),obj=round(float(r.objective_value),4),cost=round(float(r.predicted_cost),3),miss=round(float(r.dhw_breach_cost or 0),1),
      plan=hashlib.sha1(np.asarray(r.power_schedule,float).tobytes()+(b"" if d is None else np.asarray(d,float).tobytes())).hexdigest()[:12],
      spent=round(self.work.spent) if work else None,dropped=dict(self.work.dropped) if work else None,room=round(float(np.min(r.room_temp_trajectory)),2),status=r.status)
    return r
O.HeatPumpOptimizer.optimize=optimize
combos=stress.sweep_combinations(); i0,n=map(int,shard.split("/"))
with open(outf,"a") as f:
    for i,c in list(enumerate(combos))[i0::n]:
        c=dict(c); label=c.pop("label")
        stress.build_case(**c)
        print(json.dumps({"set":"setup","i":label,"budget":budget,**LAST}),file=f,flush=True)
