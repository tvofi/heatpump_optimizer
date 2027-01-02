"""A solver that stops later (each descent's tolerance 1000 times finer) in one kind of house: counted work in the sweep's rows of it, and on heating days the sweep left out at 61c318de150."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
from heatpump_optimizer import optimizer as o
cs=stress.sweep_combinations(); C={c["label"]:{k:v for k,v in c.items() if k!="label"} for c in cs}
K={l:stress.solve_kinds(*b)[0] for l,b in stress.built_plants(cs).items()}
want=dict.fromkeys([a for a in sys.argv[1:]]) if sys.argv[1:] else {"zone groups, no tank":"summer/zone-groups/dhw","two zones, a wood tank":"summer/2z/space/wood-two-tank","one zone, a small tank behind a valve":None}
real=o.minimize
def finer(*a,**k):
    op=dict(k.get("options") or {})
    for n in("ftol","gtol"):
        if n in op: op[n]=op[n]/1000
    k["options"]=op; return real(*a,**k)
def one(c):
    r=stress.build_case(**c); return int(r["solver_evals"]),float(r["solve_cpu_ms"]),float(r["result"].objective_value)
for kind,src in want.items():
    rows={l:C[l] for l in K if K[l]==kind}
    if src: rows["(left out) "+src.replace("summer","shoulder")]=dict(C[src],season="shoulder")
    elif kind=='one zone, a small tank behind a valve':
        c=dict(C["winter/1z/small-tank"]); c.pop("work_budget"); rows["(left out) summer/1z/small-tank"]=dict(c,season="summer"); rows["(left out) shoulder/1z/small-tank"]=dict(c,season="shoulder")
    for l,c in rows.items():
        a=one(c); o.minimize=finer
        try: b=one(c)
        finally: o.minimize=real
        print(f"{kind} | {l}: evals {a[0]} -> {b[0]} ({b[0]/a[0]:.2f}x), cpu {a[1]:.0f} -> {b[1]:.0f} ms ({b[1]/a[1]:.2f}x), objective {a[2]:.6f} -> {b[2]:.6f}",flush=True)
