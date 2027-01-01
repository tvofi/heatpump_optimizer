"""Largest sub-step count each sweep scenario's solve walks, and a valved house with a small tank beside them."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
from heatpump_optimizer import zone_physics as z, thermal_model as t
import heatpump_optimizer, pkgutil
real=z.nzone_substeps; seen=[]
def w(*a,**k):
    r=real(*a,**k); seen.append(int(r)); return r
mods=[m for n,m in list(sys.modules.items()) if n.startswith("heatpump_optimizer") and getattr(m,"nzone_substeps",None) is real]
for m in mods: m.nzone_substeps=w
print("patched in",[m.__name__ for m in mods])
only=sys.argv[1:]
combos=stress.sweep_combinations()
V={"buffer_max_temperature":70.0,"mixing_valve_mode":"manual"}
extra=[dict(season="winter",two_zone=tz,dhw=False,config={**V,"buffer_tank_volume":l},state={"buffer_tank_temperature":32.0},label=f"PROBE {'2z' if tz else '1z'} valve {l:.0f} l") for tz in(False,True) for l in (35.,100.,750.)]
for c in combos+extra:
    c=dict(c);lb=c.pop("label")
    if not c.get("config") : continue
    seen.clear(); r=stress.build_case(**c)
    print(f"{lb}: n_sub max {max(seen) if seen else '-'}; {r['solve_cpu_ms']/1000:.2f} s, evals {r['solver_evals']}, simulate {r['solver_simulate_steps']}, kind {stress.house_kind(r['params'])}",flush=True)
