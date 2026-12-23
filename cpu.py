"""cpu.py <tree> <tag> <out.jsonl>: CPU ms of one cold solve per scenario, in a fresh process after a small warm-up solve."""
import json, os, sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
root, tag, out = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3])
os.chdir(root)
for p in ("custom_components","tests/hastub","tests"): sys.path.insert(0, os.path.join(root,p))
import gc, stress
from heatpump_optimizer import optimizer as om
assert os.path.realpath(om.__file__).startswith(os.path.realpath(root)+os.sep)
S={c["label"]:c for c in map(dict,stress.sweep_combinations())}
def go(l):
    c=dict(S[l]); c.pop("label"); gc.collect(); r=stress.build_case(**c); return round(r["solve_cpu_ms"],2)
go("summer/2z/dhw")
row={l:go(l) for l in ("shoulder/tariff+pv+cycle","winter/2z/dhw","shoulder/pv")}
open(out,"a").write(json.dumps({"tag":tag,**row})+"\n")
