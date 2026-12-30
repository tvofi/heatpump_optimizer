"""budget.py <checkout> <arm: asis|8|1>: the stress ratio of winter/1z/space/valve-hybrid, three samples."""
import sys,os; R,arm=sys.argv[1:3]; os.chdir(R); sys.path[:0]=["/".join([R,x]) for x in("tests","tests/hastub","custom_components")]; sys.argv=["stress.py"]
import stress as S
from heatpump_optimizer import valve_store as vs
if arm!="asis":
    if not hasattr(vs,"_lift_substeps"): raise SystemExit("no _lift_substeps")
    vs._lift_substeps=lambda *a:int(arm)
c=[c for c in S.sweep_combinations() if c["label"]=="winter/1z/space/valve-hybrid"]
for _ in range(3):
    x=dict(c[0]);x.pop("label"); u0=S.reference_solve()[1]; run=S.build_case(**x); u1=S.reference_solve()[1]
    ms=run["solve_cpu_ms"]; r=run["result"]; print(f"{arm}: {ms:.0f} ms, reference {u0:.1f}/{u1:.1f} ms, ratio {ms/((u0+u1)/2):.1f}, evals {run['solver_evals']}, sim {run['solver_simulate_steps']}, cost {r.predicted_cost:.4f}",flush=True)
