# At every take-back (short step k, charged step j): does any extra power at a step the take-back blocks (<= j, under
# full, not above its ceiling) still raise temps[k+1]?  Null: the same question where the charge was NOT taken back.
import sys, numpy as np
sys.path[:0]=['tests/hastub','custom_components','tests','.']
from heatpump_optimizer import dhw_planner as dp
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
from heatpump_optimizer.optimizer import OptimizationConfig
code=open(dp.__file__).read()
A='                plan[last[1]], blocked[k], walk_from, last = last[2], last[1], last[1], None\n'
assert code.count(A)==1
code=code.replace(A,'                HOOK(self,ctx,initial_temp,draw_rates,plan.copy(),k,last,True)\n'+A)
C='            last = None\n\n            needed_kwh'
assert code.count(C)==1
code=code.replace(C,'            if last is not None and k==last[0]: HOOK(self,ctx,initial_temp,draw_rates,plan.copy(),k,last,False)\n'+C)
n={True:[0,0,0,0.],False:[0,0,0,0.]}
def HOOK(pl,ctx,t0,dr,plan,k,last,back):
    def T(p):
        t=np.full(ctx.n_steps+1,float(t0)); pl._dhw_extend_temps(t,0,p,ctx.outdoor_temps,dr,ctx.dt,ctx.humidity); return t[k+1]
    plan[last[1]]=last[2]; b=T(plan); s=n[back]; s[0]+=1; best=0.
    for i in range(last[1]+1):
        if plan[i]<ctx.p_dhw_max-1e-6:
            q=plan.copy(); q[i]=ctx.p_dhw_max; best=max(best,T(q)-b)
    s[1]+= best>1e-9; s[2]+= best>.05; s[3]=max(s[3],best)
exec(compile(code,dp.__file__,'exec'),dp.__dict__); dp.HOOK=HOOK
rng=np.random.default_rng(5)
import time; t=time.time(); c=0
while time.time()-t<50 and c<4000:
    c+=1; N=24
    p=ThermalParameters(dhw_enabled=True,dhw_tank_volume=float(rng.choice([120,200,300])),dhw_cooling_rate=float(rng.uniform(.1,.6)))
    pl=dp.DhwPlanner(ThermalModel(p),OptimizationConfig(horizon_hours=24,time_step_minutes=60),None,None)
    pr=rng.uniform(.1,3,N)
    ctx=dp._DhwPlanContext(prices=pr,import_prices=pr,outdoor_temps=np.full(N,float(rng.uniform(-20,10))),humidity=None,n_steps=N,dt=1.0,store=p.dhw_store,p_dhw_max=float(rng.uniform(1,4)),min_run_power=.6,max_lead_steps=int(rng.choice([4,8,24])))
    req=np.where(rng.random(N)<.3,rng.uniform(45,60,N),0.); dr=np.where(rng.random(N)<.3,rng.uniform(0,3,N),0.)
    ip=np.where(rng.random(N)<.3,rng.uniform(.6,ctx.p_dhw_max,N),0.) if c%2 else None
    pl._plan_dhw_cheapest_first(ctx,float(rng.uniform(15,55)),req,dr,np.full(N,float(rng.choice([60,65,70]))),initial_plan=ip)
print('cases',c)
for b,s in n.items(): print('taken back' if b else 'null: kept', 'events',s[0],'blocked step still useful >1e-9 K',s[1],'>0.05 K',s[2],'max K',s[3])
