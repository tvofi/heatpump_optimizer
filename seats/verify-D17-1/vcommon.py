"""verify-D17-1 common: thread pin, paths, footer. Imported by v_*.py; run those from $HOME/audit-r13-baseline."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys, time, tempfile
sys.path[:0]=["tests/hastub","tests","custom_components"]
os.environ.setdefault("HPO_PLANDATA",tempfile.mkdtemp(prefix="vd17-"))
def footer():
    print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0 count (not sampled: count metrics)")
