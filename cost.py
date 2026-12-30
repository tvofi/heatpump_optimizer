# Same random cases: worst shortfall and cost of the greedy plan. tree vs `==` (block only the step that did not help) vs no take-back.
import sys, time, numpy as np
sys.path[:0]=['tests/hastub','custom_components','tests','.']
from heatpump_optimizer import dhw_planner as dp
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
from heatpump_optimizer.optimizer import OptimizationConfig
src=open(dp.__file__).read()
A='                if j <= blocked.get(k, -1):\n'; assert src.count(A)==1
G='if last is not None and k == last[0] and float(temps[k + 1]) <= last[3]:'; assert src.count(G)==1
ID='blocked[k], walk_from, last = last[2], last[1], last[1], None'; assert src.count(ID)==1
V={'tree':src,
   'only-j':src.replace(A,'                if j in blocked.get(k, ()):\n').replace('plan[last[1]], '+ID,'plan[last[1]], blocked[k], walk_from, last = last[2], blocked.get(k, ()) + (last[1],), last[1], None'),
   'no-takeback':src.replace(G,'if False:')}
def run(name,seed0,N=24):
    g=dict(dp.__dict__); exec(compile(V[name],dp.__file__,'exec'),g); P=g['DhwPlanner']; W=[0]; w=g['walk_to_shortfall']
    def cw(*a): W[0]+=1; return w(*a)
    g['walk_to_shortfall']=cw
    rng=np.random.default_rng(5); out=[]
    for c in range(1,4001):
        p=ThermalParameters(dhw_enabled=True,dhw_tank_volume=float(rng.choice([120,200,300])),dhw_cooling_rate=float(rng.uniform(.1,.6)))
        pl=P(ThermalModel(p),OptimizationConfig(horizon_hours=24,time_step_minutes=60),None,None)
        pr=rng.uniform(.1,3,N)
        ctx=g['_DhwPlanContext'](prices=pr,import_prices=pr,outdoor_temps=np.full(N,float(rng.uniform(-20,10))),humidity=None,n_steps=N,dt=1.0,store=p.dhw_store,p_dhw_max=float(rng.uniform(1,4)),min_run_power=.6,max_lead_steps=int(rng.choice([4,8,24])))
        req=np.where(rng.random(N)<.3,rng.uniform(45,60,N),0.); dr=np.where(rng.random(N)<.3,rng.uniform(0,3,N),0.)
        ip=np.where(rng.random(N)<.3,rng.uniform(.6,ctx.p_dhw_max,N),0.) if c%2 else None
        t0=float(rng.uniform(15,55)); mx=np.full(N,float(rng.choice([60,65,70])))
        W[0]=0; plan=pl._plan_dhw_cheapest_first(ctx,t0,req,dr,mx,initial_plan=ip)
        t=np.full(N+1,t0); pl._dhw_extend_temps(t,0,plan,ctx.outdoor_temps,dr,1.0,None)
        out.append((max(0,float(np.max(np.minimum(req,mx)-t[1:]))),float(plan@pr),W[0]))
    return np.array(out)
if __name__=='__main__':
    np.save(sys.argv[2],run(sys.argv[1],5))
