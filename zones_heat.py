"""Zone groups without a tank on a heating day: its cost beside the sweep's rows of that kind, and whether twice the starts there moves any sweep row."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
from heatpump_optimizer import optimizer as o
combos={c["label"]:{k:v for k,v in c.items() if k!="label"} for c in stress.sweep_combinations()}
kinds={l:stress.solve_kinds(*b)[0] for l,b in stress.built_plants(stress.sweep_combinations()).items()}
rows={l:combos[l] for l in kinds if "groups" in l}
for s in("winter","shoulder"): rows[f"(not in the sweep) {s}/zone-groups/dhw"]=dict(combos["summer/zone-groups/dhw"],season=s)
def one(c):
    r=stress.build_case(**c); return int(r["solver_evals"]),float(r["solve_cpu_ms"]),float(r["result"].objective_value)
# a fault only a heating day shows: the objective is walked a second time when the day asks for real heat in a house of zone groups
real=o.ranked_starts
def twice(*a,**k):
    r=real(*a,**k); return list(r)+list(r)
for l,c in rows.items():
    e,ms,ob=one(c); o.ranked_starts=twice
    try: e2,ms2,ob2=one(c)
    finally: o.ranked_starts=real
    print(f"{l}: {kinds.get(l,'zone groups, no tank')}; evals {e} -> {e2} ({e2/e:.2f}x), cpu {ms:.0f} -> {ms2:.0f} ms ({ms2/ms:.2f}x), plan {'same' if abs(ob-ob2)<1e-6 else 'moved'}",flush=True)
