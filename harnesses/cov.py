"""D9-s3 M2 harness: which production files does the stress gate's solve path execute?
Run: cd <baseline> && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components python3 /path/cov.py [--all]
Key: per production file, calls counted by stress.production_calls (PY_START+CALL in that file) summed over
calls_population (default) or the full sweep (--all). RESULT lines: files_executed, files_zero.
"""
import os, sys, json, glob, time
os.environ.setdefault("OMP_NUM_THREADS","1")
root=os.getcwd()
for p in ("custom_components","tests/hastub","tests"): sys.path.insert(0,os.path.join(root,p))
argv=sys.argv; sys.argv=[argv[0]]
import importlib
t=time.time()
import stress
from heatpump_optimizer import optimizer as _opt
PKG=os.path.dirname(os.path.abspath(_opt.__file__))
combos=stress.sweep_combinations()
table=stress.load_budget_table()
pop = combos if "--all" in argv else stress.calls_population(combos, table)
tot={}
for c in pop:
    spec={k:v for k,v in c.items() if k!="label"}
    _,files=stress.production_calls(lambda: stress.build_case(**spec), PKG)
    for f,n in files.items(): tot[f]=tot.get(f,0)+n
universe=sorted(os.path.basename(p) for p in glob.glob(os.path.join(PKG,"*.py")))
zero=[f for f in universe if tot.get(f,0)==0]
print("scenarios", len(pop), "of sweep", len(combos), "secs", round(time.time()-t))
for f in universe: print(f"{tot.get(f,0):>10} {f}")
print("RESULT universe", len(universe))
print("RESULT files_executed", len(universe)-len(zero))
print("RESULT files_zero", len(zero))
json.dump({"calls":tot,"zero":zero,"universe":universe}, open(os.environ.get("COV_OUT","/home/user/d9/cov.json"),"w"),indent=1)
