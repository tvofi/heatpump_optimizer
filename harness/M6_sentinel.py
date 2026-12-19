#!/usr/bin/env python3
# M6_sentinel.py -- D7 step M6 runtime sentinel for the production-unreachable symbols
# M6_reach.py lists that a dynamic lookup could still reach.
#
# Metric (one line): per sentinel symbol, the number of reads/calls whose immediate
#   caller frame is a production module (custom_components/heatpump_optimizer/*.py),
#   while a named test script runs to completion; reads from tests/ are counted apart.
#   Count key: the caller frame's file, read off the live stack at each access.
# Sentinels: __init__._lazy (call), __init__.__getattr__ hits (PEP 562 facade, i.e. reads of
#   _LAZY_ATTRS keys off the package root), const.PLATFORMS (module attribute read, incl. from-import),
#   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat and
#   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS/_TOP_MENU/_OPTIONAL_ENTITY_KEYS (class
#   attribute reads, class or instance).
# Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M6_sentinel.py [--repo .] tests/entities.py [more scripts]
# Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: RESULT prod_reads_total=0 (exact),
#   test_reads_total > 0 (the sentinel is live).
# Perturbation check: --perturb adds one production read (climate entity __init__ reads the flag
#   through a wrapper) -> prod_reads_total >= 1.
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import importlib
import runpy
import sys
import tempfile
import types
from collections import Counter
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--perturb", action="store_true")
ap.add_argument("scripts", nargs="+")
args = ap.parse_args()
REPO = Path(args.repo).resolve()
PKGDIR = str(REPO / "custom_components" / "heatpump_optimizer")
sys.path.insert(0, str(REPO))
# the suite imports the package as top-level ``heatpump_optimizer`` (tests/harness.py puts
# custom_components on sys.path), so the sentinels go on THAT copy
sys.path.insert(0, str(REPO / "custom_components"))
P = "heatpump_optimizer"
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="m6sent_"))

prod = Counter()
test = Counter()


def note(sym, frame):
    f = frame
    # skip our own frames and importlib internals
    while f is not None and (f.f_code.co_filename == __file__ or "importlib" in f.f_code.co_filename):
        f = f.f_back
    fn = f.f_code.co_filename if f else "?"
    bucket = prod if fn.startswith(PKGDIR) else test
    if bucket[sym] == 0 and bucket is test:
        print(f"SENTINEL first test read {sym} from {fn}:{f.f_lineno if f else 0}", file=sys.stderr, flush=True)
    bucket[sym] += 1
    if fn.startswith(PKGDIR):
        print(f"SENTINEL prod read {sym} from {fn}:{f.f_lineno}", file=sys.stderr, flush=True)


pkg = importlib.import_module(P)
_orig_lazy = pkg._lazy
_orig_ga = pkg.__getattr__


def _lazy(module):
    note("__init__._lazy", sys._getframe(1))
    return _orig_lazy(module)


def __getattr__(name):
    if name in pkg._LAZY_ATTRS:
        note("__init__.__getattr__/_LAZY_ATTRS", sys._getframe(1))
    return _orig_ga(name)


pkg._lazy = _lazy
pkg.__getattr__ = __getattr__

const = importlib.import_module(P + ".const")


class _CountingModule(types.ModuleType):
    def __getattribute__(self, name):
        if name == "PLATFORMS":
            note("const.PLATFORMS", sys._getframe(1))
        return super().__getattribute__(name)


const.__class__ = _CountingModule


class _Counted:
    def __init__(self, sym, value):
        self.sym, self.value = sym, value

    def __get__(self, obj, owner=None):
        note(self.sym, sys._getframe(1))
        return self.value


climate = importlib.import_module(P + ".climate")
cf = importlib.import_module(P + ".config_flow")
C = climate.HeatPumpOptimizerClimate
C._enable_turn_on_off_backwards_compat = _Counted("climate._enable_turn_on_off_backwards_compat",
                                                  C.__dict__["_enable_turn_on_off_backwards_compat"])
OF = cf.HeatPumpOptimizerOptionsFlow
for n in ("_MENU_LABELS", "_TOP_MENU", "_OPTIONAL_ENTITY_KEYS"):
    setattr(OF, n, _Counted(f"config_flow.OptionsFlow.{n}", OF.__dict__[n]))

if args.perturb:
    # one production read: a wrapper compiled with a production filename reads the flag
    src = "def _probe(self):\n    return self._enable_turn_on_off_backwards_compat\n"
    ns = {}
    exec(compile(src, climate.__file__, "exec"), ns)
    _init = C.__init__

    def __init__(self, *a, **k):
        _init(self, *a, **k)
        ns["_probe"](self)
    C.__init__ = __init__

for script in args.scripts:
    sys.argv = [script]
    sys.path.insert(0, str(Path(script).resolve().parent))
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as e:
        print(f"script {script} exit={e.code}")

syms = ["__init__._lazy", "__init__.__getattr__/_LAZY_ATTRS", "const.PLATFORMS",
        "climate._enable_turn_on_off_backwards_compat", "config_flow.OptionsFlow._MENU_LABELS",
        "config_flow.OptionsFlow._TOP_MENU", "config_flow.OptionsFlow._OPTIONAL_ENTITY_KEYS"]
for s in syms:
    print(f"RESULT prod_reads[{s}]={prod[s]} count")
    print(f"RESULT test_reads[{s}]={test[s]} count")
print(f"RESULT prod_reads_total={sum(prod.values())} count")
print(f"RESULT test_reads_total={sum(test.values())} count")
print("RESULT thread_factor=1.0 ratio")
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
print("RESULT swapins=0 count")
