"""Shared harness prelude: thread pin, paths, the closing RESULT lines (COMMON.md, README harness contract)."""
import os, sys, time, resource
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
for _p in ("custom_components", "tests", "tests/hastub"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
_p0, _t0 = time.process_time(), time.thread_time()

def result(name, value, unit=""):
    print(f"RESULT {name}={value} {unit}".rstrip(), flush=True)

def close():
    p, t = time.process_time() - _p0, time.thread_time() - _t0
    result("thread_factor", round(p / max(t, 1e-9), 3))
    result("load1", round(os.getloadavg()[0], 2))
    result("swapins", resource.getrusage(resource.RUSAGE_SELF).ru_nswap)
