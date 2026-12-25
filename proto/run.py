"""run.py TREE OUT BUDGET|none SHARD/N : the 51 rows under a budget in units."""
import hashlib, os, sys
tree, outf, budget, shard = sys.argv[1:5]
here=os.path.dirname(os.path.abspath(__file__)); outf=os.path.abspath(outf)
sys.argv=["x",tree,"/dev/null","none"]
exec(open(here+"/houses.py").read())
from heatpump_optimizer.thermal_model import ThermalModel as Model
try:
    from heatpump_optimizer import work
except ImportError: work=None
st,opt=Model.simulate_dhw_step,O.HeatPumpOptimizer.optimize
LAST={}
if work:
    q=1/work.TANK_STEPS_PER_UNIT
    def step(self,*a,**k):
        work.current().spent+=q
        return st(self,*a,**k)
    Model.simulate_dhw_step=step
def optimize(self,*a,**k):
    if work: self.work_budget=None if budget=="none" else float(budget)
    r=opt(self,*a,**k)
    LAST.update(plan=hashlib.sha1(np.asarray(r.power_schedule,float).tobytes()+np.asarray(r.dhw_power_schedule,float).tobytes()).hexdigest()[:12],
        spent=round(self.work.spent) if work else None, dropped=dict(self.work.dropped) if work else None,
        room=round(float(np.min(r.room_temp_trajectory)),2) if hasattr(r,"room_temp_trajectory") else None)
    return r
O.HeatPumpOptimizer.optimize=optimize
i0,n=map(int,shard.split("/"))
rows=[("cell",i,w) for i,w in enumerate(CELLS)]+[("house",i,w) for i,w in enumerate(HOUSES)]
with open(outf,"a") as f:
    for s,i,w in rows[i0::n]:
        print(json.dumps({"set":s,"i":i,"what":w,"budget":budget,**solve(*w),**LAST}),file=f,flush=True)
