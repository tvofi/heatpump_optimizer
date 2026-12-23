"""Shared by this seat's harnesses: the thread pin, and the contract's thread_factor / load1 / swapins lines at exit."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v, "1")
import atexit, resource, sys, time
def _tail():
    if "--list" in sys.argv: return
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap} count")
atexit.register(_tail)
