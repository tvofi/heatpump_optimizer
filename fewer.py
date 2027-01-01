"""A solver that does strictly less work (each multi-start keeps its best-ranked start only) judged by judge_solve_cpu."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress,numpy as np
from heatpump_optimizer import optimizer as o
combos=stress.sweep_combinations(); by={c["label"]:{k:v for k,v in c.items() if k!="label"} for c in combos}
kinds={l:stress.solve_kinds(*b) for l,b in stress.built_plants(stress.sweep_combinations()).items()}
real=o.ranked_starts
def one(*a,**k): return real(*a,**k)[:1]
def med(lb,n=3):
    r=[stress.build_case(**by[lb]) for _ in range(n)]
    return dict(evals=int(r[0]["solver_evals"]),simulate=int(r[0]["solver_simulate_steps"]),objective=float(r[0]["result"].objective_value),kernel_ms=float(np.median([x["solver_kernel_ms"] for x in r])),dhw_steps=r[0]["solver_dhw"][0],dhw_kernel_ms=float(np.median([x["solver_dhw"][1] for x in r])),solve_cpu_ms=float(np.median([x["solve_cpu_ms"] for x in r])))
base={};here={}
labs=sys.argv[1:] or list(by)
for lb in labs:
    base[lb]=med(lb); o.ranked_starts=one
    try: here[lb]=med(lb)
    finally: o.ranked_starts=real
g=lambda k:{l:r[k] for l,r in here.items()}
d=stress.work_drift_compare(g("evals"),g("simulate"),g("objective"),g("kernel_ms"),base,observed_dhw={l:(r["dhw_steps"],r["dhw_kernel_ms"]) for l,r in here.items()})
rat=stress.solve_cpu_ratios(g("solve_cpu_ms"),g("evals"),g("simulate"),base,d.covered)
for l in labs:
    b,h=base[l],here[l]
    print(f"{l}: covered {l in d.covered}; CPU {b['solve_cpu_ms']:.0f} -> {h['solve_cpu_ms']:.0f} ms ({h['solve_cpu_ms']/b['solve_cpu_ms']:.2f}x), evals {b['evals']} -> {h['evals']}, simulate {b['simulate']} -> {h['simulate']}, judged ratio {rat.get(l,float('nan')):.2f}",flush=True)
s,_=stress.judge_solve_cpu(rat,lambda ls:(None,"medians of three already"))
times,un,_=stress.judge_kind_time(g("solve_cpu_ms"),base,kinds,lambda ls:(None,""))
KI=[k for k,(q,_) in times.items() if stress.solve_cpu_over_verdict(q)]
print("SLOW KINDS",KI);print("SLOW SCENARIOS",s);print("KERNEL",d.cost_over)
