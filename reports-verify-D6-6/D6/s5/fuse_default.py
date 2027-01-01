#!/usr/bin/env python3
"""metric: kW capacity entry_config.EntryConfig.fuse_kw arms the fuse guard with at the default main fuse
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/fuse_default.py [--perturb]
expected: RESULT fuse_guards_armed_by_default=0 (exact); --perturb (const.DEFAULT_MAIN_FUSE_A 0 -> 16): 1
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, linux x86_64"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "custom_components"))
from heatpump_optimizer import const  # noqa: E402
if "--perturb" in sys.argv:
    const.DEFAULT_MAIN_FUSE_A = 16
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
kw = EntryConfig.from_mapping({const.CONF_MAIN_FUSE_A: const.DEFAULT_MAIN_FUSE_A}).fuse_kw()
print(f"fuse_kw at the default={kw}")
print(f"RESULT fuse_guards_armed_by_default={int(kw is not None)} guards")
print(f"RESULT null_control_16A={EntryConfig.from_mapping({const.CONF_MAIN_FUSE_A: 16}).fuse_kw():.2f} kW")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "0"))
