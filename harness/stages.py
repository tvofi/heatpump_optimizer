import sys,os,numpy as np
sys.path.insert(0,os.path.expandvars("$HOME/rev/harness"))
import plan_reds as PR
ns=PR.fresh()
i=PR.find("serves the hot water in every cell")[0]
for j in [j for j in range(i) if PR.stores(PR.TOP[j])&{"_cbs_solve","_cbs_cells"}]: PR.closure(j+1,ns,{n for n in PR.stores(PR.TOP[j])})
from heatpump_optimizer import dhw_planner as dp, dhw_charges as dc
P=dp.DhwPlanner; np.set_printoptions(precision=2,suppress=True,linewidth=220)
on=lambda d:{int(k):round(float(d[k]),2) for k in np.nonzero(np.asarray(d)>1e-6)[0]}
done=[0]
def wrap(name):
    f=getattr(P,name)
    def g(self,*a,**k):
        r=f(self,*a,**k)
        if done[0]==0 and r is not None:
            c=next((x for x in a if isinstance(x,dp._DhwPlanContext)),None)
            print(name,on(r))
            if name=="_plan_dhw_min_cost":
                for q in("requirement","max_temp","draw_rates"): print("  ",q,np.asarray(k[q]))
                print("   run",c.p_dhw_max,c.min_run_power,"lead",c.max_lead_steps,"store",c.store,"decay",c.tank_decay,"off",k["forced_off"])
                g.c=(c,k)
            cc,kk=P._plan_dhw_min_cost.c
            t=self._ctx_temps(cc,kk["initial_temp"],kk["draw_rates"],r); gg=np.maximum(0,np.asarray(kk["requirement"])-t[1:])
            print("   temps",t[1:36]); print("   gaps",{int(z):round(float(gg[z]),2) for z in np.nonzero(gg>.05)[0]})
        return r
    setattr(P,name,g)
for n in("_plan_dhw_min_cost","_plan_dhw_cheapest_first","_apply_dhw_min_run","_ctx_clamp","_repair_dhw_floor"): wrap(n)
b=P._build_dhw_requirements
def bb(self,*a,**k):
    r=b(self,*a,**k); print("BUILD",done[0],on(r[0].schedule),"demand",k.get("space_demand") is not None); done[0]+=1; return r
P._build_dhw_requirements=bb
cell=ns["_cbs_cells"][int(sys.argv[1])]; print(cell)
r=ns["_cbs_solve"](*cell)[0]; print("ship",on(r.dhw_power_schedule),r.dhw_breach_cost)
