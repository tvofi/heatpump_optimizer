"""Shared scaffolding for the ex1 harnesses (D1 round12pre k3): thread pin,
perturbed-copy import, trailer RESULT lines. Not a harness itself."""
import os
for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
import shutil
import sys
import tempfile
import time

ROOT = os.getcwd()
PKG = os.path.join(ROOT, "custom_components", "heatpump_optimizer")
_T0 = (time.process_time(), time.thread_time())


def setup_paths(edits=()):
    """Put the stub HA first, import tests/harness, then (when ``edits`` is
    non-empty) a temp copy of the package with each (file, old, new) one-line
    edit applied ahead of the tree's own package. Returns the temp root."""
    sys.path.insert(0, os.path.join(ROOT, "tests", "hastub"))
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    import harness  # noqa: F401  (inserts the tree's custom_components)
    tmp = tempfile.mkdtemp(prefix="d1k3ex1-")
    if edits:
        dst = os.path.join(tmp, "heatpump_optimizer")
        shutil.copytree(PKG, dst, ignore=shutil.ignore_patterns("__pycache__"))
        for rel, old, new in edits:
            path = os.path.join(dst, rel)
            text = open(path, encoding="utf-8").read()
            assert text.count(old) == 1, (rel, old, text.count(old))
            open(path, "w", encoding="utf-8").write(text.replace(old, new))
        sys.path.insert(0, tmp)
    return tmp


def trailer():
    pc, tc = time.process_time() - _T0[0], time.thread_time() - _T0[1]
    print(f"RESULT thread_factor={pc / tc if tc > 0 else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    swap = 0
    try:
        for line in open("/proc/vmstat"):
            if line.startswith("pswpin "):
                swap = int(line.split()[1])
    except OSError:
        pass
    print(f"RESULT swapins={swap}")
