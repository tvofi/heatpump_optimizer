"""V2 of D12-s3-76. Run: python3 $HOME/verify-D12-3/v76_dead_switch.py
Metric: presence axes of the D12 population whose absent->present switch value (switch_of's own) leaves EntryConfig unchanged,
though a list of it does not; and the pair cells holding that `absent` level. Null: every scalar entity axis."""
import common, sys, io, contextlib
sys.path[:0]=["tools/audit"]
import product_reads as pr
from pathlib import Path
from custom_components.heatpump_optimizer.entry_config import EntryConfig as EC
R=Path.cwd()
with contextlib.redirect_stderr(io.StringIO()): axes,_=pr.census.population_axes(R)
obs=pr.observables(str(R),axes); items=pr.universe(str(R),"d12-cells",pairs=True); ok=dead=other=0; names=[]
import dataclasses
F=[f.name for f in dataclasses.fields(EC)]
def view(e): return repr([(f,getattr(e,f)) for f in F if not isinstance(getattr(e,f),(dict,)) and 'MappingProxy' not in type(getattr(e,f)).__name__ and f not in ('raw','source','mapping')])
assert view(EC.from_mapping({}))==view(EC.from_mapping({}))
for ax,o in obs.items():
    if not(isinstance(o,tuple) and o[0]=="presence"): continue
    sw=pr.switch_of(o,axes[ax],"absent",0); k=sw["keys"][0]; b=view(EC.from_mapping({}))
    s,l=view(EC.from_mapping({k:sw["to"]})),view(EC.from_mapping({k:[sw["to"]]}))
    if s!=b: ok+=1
    elif l!=b: dead+=1; names.append(ax)
    else: other+=1
n=[sum(i.startswith("pair ") and f"{a}=absent" in i for i in items) for a in names]
print(f"RESULT switch_moves_config={ok} dead_for_list_axes={dead} {names} pair_cells={n} neither_moves={other}"); common.tail()
