"""Shared pin/closing lines and coordinator builder for verify-D2-4 (baseline 9b111749, Linux x86-64, 4 cpu).
Run each v_*.py from the baseline tree's root: PYTHONPATH=tests/hastub:custom_components:tests:<this dir> python3 <this dir>/v_x.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import time, asyncio, logging
logging.disable(logging.CRITICAL)
_c,_t=time.process_time(),time.thread_time()
def result(n,v,u=""): print(f"RESULT {n}={v} {u}",flush=True)
def close():
    result("thread_factor",round((time.process_time()-_c)/max(time.thread_time()-_t,1e-9),3)); result("load1",round(os.getloadavg()[0],2))
def coord(**cfg):
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    return HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data={"tibber_token":"t","weather_entity":"weather.home",**cfg}))
