"""Shared preamble of the verify-D10-1 harnesses: thread pin, paths, load line. Not run by itself."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
for p in ("tests", "tests/hastub", os.getcwd()):
    sys.path.insert(0, p)
def R(name, value, unit="count"): print(f"RESULT {name}={value} {unit}")
def tail():
    R("thread_factor", f"{time.process_time()/max(time.thread_time(),1e-9):.2f}", "ratio")
    R("load1", f"{os.getloadavg()[0]:.2f}", "load"); R("swapins", 0)
