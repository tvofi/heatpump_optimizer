"""Thread pin and RESULT tail shared by h3/h4 (import first, before numpy). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import sys, time, resource
sys.path[:0] = ["tests", "custom_components", "."]
_P, _T = time.process_time(), time.thread_time()
def tail():
    print(f"RESULT thread_factor={(time.process_time()-_P)/(time.thread_time()-_T):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")
