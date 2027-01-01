"""Shared pin and paths for verify-D12-3's harnesses. Not run alone."""
import os, sys, time
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
sys.path[:0] = [os.getcwd(), "dev/audit/rounds/round13/D12/s3", "tests/hastub", "tests", "custom_components"]
def tail():
    print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
