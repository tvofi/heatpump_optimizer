"""D9-s3 M2 harness: per-production-file share of stress-judged solve CPU (cProfile tottime), and
share inside the kernel seams SolverWork meters. Run from baseline root:
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 prof.py
Key: tottime by co_filename over stress.calls_population; seam share = cumtime of ThermalModel.simulate_step +
simulate_trajectory_batch (+ dhw step seam) / total. Provisional (CPU); ratios only.
"""
import os, sys, cProfile, pstats, collections
root=os.getcwd()
for p in ("custom_components","tests/hastub","tests"): sys.path.insert(0,os.path.join(root,p))
sys.argv=[sys.argv[0]]
import stress
from heatpump_optimizer import optimizer as _opt
PKG=os.path.dirname(os.path.abspath(_opt.__file__))
pop=stress.calls_population(stress.sweep_combinations(), stress.load_budget_table())
byfile=collections.Counter(); byfunc=collections.Counter(); total=0.0; seam=0.0
for c in pop:
    spec={k:v for k,v in c.items() if k!="label"}
    pr=cProfile.Profile(); pr.enable(); stress.build_case(**spec); pr.disable()
    st=pstats.Stats(pr).stats
    for (fn,ln,name),(cc,nc,tt,ct,callers) in st.items():
        total+=tt
        if fn.startswith(PKG): byfile[os.path.basename(fn)]+=tt; byfunc[(os.path.basename(fn),name)]+=tt
        else: byfile["<non-production>"]+=tt
    sw=[ct for (fn,ln,name),(cc,nc,tt,ct,_) in st.items() if fn.endswith("tests/stress.py") and name in ("counting_step","counting_batch","counting_dhw_step","_step","_batch","_dhw_step")]
for f,t in byfile.most_common(30): print(f"{100*t/total:7.2f}% {f}")
print("--- top production functions by tottime")
for (f,n),t in byfunc.most_common(25): print(f"{100*t/total:7.2f}% {f}:{n}")
print("RESULT scenarios", len(pop))
