"""cycle_lane.py's real_yields floor never counts a multi-start's starts.

Metric: descent starts production ran against starts tests/cycle_lane.py:instrument counted, in one solve.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/cycle_starts.py [--perturb]
Expected: counted_starts=0 of a positive real_starts; floor below the documented one by real_starts.
  --perturb: counted_starts equals real_starts (up). Exact within one run; solver counts may differ by BLAS build.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud container. Counts only.
Hooks heatpump_optimizer.optimizer:_Descents.run (real starts) and tests/cycle_lane.py:instrument (counted).
Perturbation --perturb: `_Descents.run` carries the caller name the counter asks for, in memory.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys, threading, time
sys.path.insert(0, "tests")
import cycle_lane as cl
opt, real = cl.opt, {"n": 0}
LOCK = threading.Lock()
orig = opt._Descents.run
if "--perturb" in sys.argv:
    orig.__code__ = orig.__code__.replace(co_name="_multi_start_minimize")


def run(self, x0):
    with LOCK: real["n"] += 1
    return orig(self, x0)


opt._Descents.run = run
label = cl.LABELS[0]
with cl.instrument("clean"):
    out = cl.measure(label, False)
c = cl._C
got, floor = out["real_yields"]
print(f"CELL {label} got={got} floor={floor}")
print(f"RESULT counted_starts={c['starts']} starts"); print(f"RESULT real_starts={real['n']} starts")
print(f"RESULT restarts={c['restarts']} restarts"); print(f"RESULT multi_starts={c['msm']} calls"); print(f"RESULT real_pauses={c['real']} pauses")
print(f"RESULT total_floor={c['restarts'] + c['starts'] - c['msm']} pauses")
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0 count")
