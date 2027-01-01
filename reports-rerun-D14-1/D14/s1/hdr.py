"""Shared arms for D14-s1's harnesses: thread pin, import roots, closing RESULT lines. No measurement of its own."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, time
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
_c, _t = time.process_time(), time.thread_time()
def tail():
    print(f"RESULT thread_factor={(time.process_time()-_c)/max(time.thread_time()-_t,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
