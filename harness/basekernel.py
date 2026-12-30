"""basekernel.py <head> <base>: valve-hybrid's stress ratio with the base's own _step_series_lift and series_lift in the head's tree, against the recorded budget."""
import sys,os; R,B=sys.argv[1:3]; os.chdir(R); sys.path[:0]=[R+"/tests",R+"/tests/hastub",R+"/custom_components"]; arm=sys.argv[3]; sys.argv=["stress.py"]
import re,stress as S
from heatpump_optimizer import valve_store as vs
if arm!="head":
    t=open(B+"/custom_components/heatpump_optimizer/valve_store.py").read()
    f=lambda n: re.search(r"^def "+n+r"\(.*?(?=^(?:def|class|@|#:|[A-Z]))",t,re.S|re.M).group(0)
    exec(f("series_lift"),vs.__dict__); b=f("_step_series_lift")
    if arm=="old": b=b.split('"""Step')[0]+"    return series_lift(circuits,flow_c,tank_c,lambda d:tank_bounded_draw(d,thermal_power,q_buf_loss,c_buf,tank_c,floor_c,dt_hours),source,design_dt_k)\n"
    exec(b,vs.__dict__)
c=[c for c in S.sweep_combinations() if c["label"]=="winter/1z/space/valve-hybrid"]
for _ in range(2):
    x=dict(c[0]);x.pop("label"); u0=S.reference_solve()[1]; run=S.build_case(**x); u1=S.reference_solve()[1]
    ms=run["solve_cpu_ms"]; print(f"{arm} law: {ms:.0f} ms CPU, ratio {ms/((u0+u1)/2):.0f}, fails the budget only above {3*124.99:.0f}; evals {run['solver_evals']}, cost {run['result'].predicted_cost:.4f}",flush=True)
