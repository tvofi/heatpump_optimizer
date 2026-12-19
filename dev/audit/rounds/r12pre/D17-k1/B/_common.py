"""Shared setup for the D17-k1 group-B harnesses (not a harness itself).

Thread pin first, then the import paths `tests/config_flow_steps.py` uses:
`tests/` for the hastub harness and `custom_components/` for the package.
Run every harness from the repository root with PYTHONPATH=tests/hastub.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import resource  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402,F401
from homeassistant.data_entry_flow import AbortFlow  # noqa: E402

from heatpump_optimizer import config_flow, const  # noqa: E402,F401

_T0 = (time.process_time(), time.thread_time())


def options_flow(entry, hass):
    flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = hass
    return flow


async def submit(flow, step, answers):
    try:
        return await getattr(flow, f"async_step_{step}")(dict(answers))
    except AbortFlow as err:
        return {"type": "abort", "reason": err.reason}


def tail():
    p, t = time.process_time() - _T0[0], time.thread_time() - _T0[1]
    print(f"RESULT thread_factor={p / t if t else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
