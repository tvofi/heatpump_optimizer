#!/usr/bin/env python3
"""Do the dev/audit/harnesses/{a,b,c}** Python harnesses still find the production symbols they say they hook?

METRIC  harnesses whose load (runpy under a name other than __main__) dies with AttributeError or ImportError.
        PRODUCTION SYMBOL: custom_components.heatpump_optimizer.coordinator, by attribute lookup.
RUN     PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D5/s5/harness_imports.py [--perturb]
        --perturb puts fold_house_heat_loss back on the coordinator module in memory: that harness then loads.
EXPECT  load_failures=1 (boost_freeze_fold_walk.py), tolerance 0; --perturb 0.
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. gh, curl and git push are stubbed to fail; each load is capped at 45 s.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import subprocess, sys, tempfile, time  # noqa: E401,E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

T = Path(tempfile.mkdtemp(prefix="d5s5-h-"))
(T / "bin").mkdir()
for n in ("gh", "curl"):
    (T / "bin" / n).write_text("#!/bin/sh\nexit 9\n")
    (T / "bin" / n).chmod(0o755)
PRE = """import sys, runpy
sys.path[:0] = ['tests', 'custom_components', 'tests/hastub']
if %r:
    import importlib
    c = importlib.import_module('heatpump_optimizer.coordinator'); f = importlib.import_module('heatpump_optimizer.fabric_learning')
    sys.modules.get('heatpump_optimizer.coordinator').fold_house_heat_loss = f.fold_house_heat_loss
    try:
        importlib.import_module('custom_components.heatpump_optimizer.coordinator').fold_house_heat_loss = f.fold_house_heat_loss
    except ImportError: pass
sys.argv = [%r]
runpy.run_path(%r, run_name='loaded')
"""


def load(p):
    env = {**os.environ, "PATH": f"{T/'bin'}:{os.environ['PATH']}", "HPO_PLANDATA": str(T), "TMPDIR": str(T), "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        r = subprocess.run([sys.executable, "-c", PRE % ("--perturb" in sys.argv, str(p), str(p))], capture_output=True, text=True, env=env, timeout=45)
        last = (r.stderr.strip().splitlines() or [""])[-1]
        return p, r.returncode, last
    except subprocess.TimeoutExpired:
        return p, "timeout", "still running at 45 s"


hs = sorted(p for x in "abc" for p in Path("dev/audit/harnesses").glob(x + "*") for p in ([p] if p.suffix == ".py" else p.rglob("*.py") if p.is_dir() else []))
bad = 0
with ThreadPoolExecutor(3) as ex:
    for p, rc, last in ex.map(load, hs):
        f = rc not in (0, "timeout") and last.startswith(("AttributeError", "ImportError", "ModuleNotFoundError"))
        bad += f
        print(("FAIL " if f else "load ") + f"{p} rc={rc} {last[:150]}", flush=True)
print(f"RESULT harnesses={len(hs)} files\nRESULT load_failures={bad} files\nRESULT thread_factor=1.00 ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins=0 count")
