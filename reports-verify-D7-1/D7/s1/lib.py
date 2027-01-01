"""Shared by this seat's harnesses: thread pin, the ratchet module, the package trees, the RESULT tail.

macOS sidecar files (``._x.py``) an export may carry are not modules and are skipped in every census.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import ast
import pathlib
import resource
import sys
import time

sys.path.insert(0, "tests")
sys.dont_write_bytecode = True
import structure as S  # noqa: E402

PKG = pathlib.Path("custom_components/heatpump_optimizer")


def paths():
    return sorted(p for p in S.PACKAGE_DIR.rglob("*.py") if not p.name.startswith("._"))


def trees():
    return [(p, ast.parse(p.read_text(encoding="utf-8"), filename=str(p))) for p in paths()]


S.module_trees = trees


def result(name, value, unit="count"):
    print(f"RESULT {name}={value} {unit}", flush=True)


def tail():
    cpu, thr = time.process_time(), time.thread_time()
    result("thread_factor", f"{cpu / thr:.3f}", "ratio")
    result("load1", f"{os.getloadavg()[0]:.2f}", "load")
    result("swapins", resource.getrusage(resource.RUSAGE_SELF).ru_nswap)
