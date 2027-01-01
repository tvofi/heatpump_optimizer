"""Which start each descent of a quick solve takes: today's plan or a structural seed."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress,numpy as np
from heatpump_optimizer import optimizer as o
combos=stress.sweep_combinations(); by={c["label"]:{k:v for k,v in c.items() if k!="label"} for c in combos}
kinds={l:stress.solve_kinds(*b) for l,b in stress.built_plants(stress.sweep_combinations()).items()}
import json,os
q=stress.quick_population(kinds,stress.load_budget_table())
real=o._multi_start_minimize
for lb in q:
    run=stress.build_case(**by[lb]); plan=np.asarray(run["result"].power_schedule,float); rows=[]
    def spy(obj,cands,*a,**k):
        c=np.asarray(cands[0],float); d=[float(np.max(np.abs(np.asarray(x,float)[:len(plan)]-plan))) if len(x)>=len(plan) else None for x in cands]
        rows.append(d); return real(obj,cands,*a,**k)
    o._multi_start_minimize=spy
    try: a=stress.solve_again(stress,run,quick=True)
    finally: o._multi_start_minimize=real
    # solve_again wraps spy in from_one, so cands has one entry here
    n=stress.solve_again(stress,run)
    print(f"{lb} [{kinds[lb][0]}]: full {run['solve_cpu_ms']:.0f} ms, next {n['solve_cpu_ms']:.0f} ms, quick {a['solve_cpu_ms']:.0f} ms; distance of each descent's start from today's plan, kW: {[round(r[0],2) if r[0] is not None else None for r in rows]}",flush=True)
