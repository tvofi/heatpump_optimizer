#!/usr/bin/env python3
"""g4_docs-data-update -- D10 gold rule `docs-data-update`: the documented poll interval vs the code's.

Metric: the coordinator's update_interval (minutes) captured from
coordinator.HeatPumpOptimizerCoordinator.__init__ on an entry with no options (the default),
and the count of documentation statements of the default interval in README.md + docs/*.md
whose number differs from it (`doc_default_mismatch`); plus the count of documented
"Recalculate every" option ranges ("<lo>–<hi>, <step> steps") that differ from the config
flow's _number(...) selector for CONF_OPTIMIZATION_INTERVAL (`doc_range_mismatch`).
Count key: the timedelta the production coordinator hands DataUpdateCoordinator.
Command: cd <export root> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g4_docs-data-update.py [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: update_interval_min=30,
doc_default_statements>=6, doc_default_mismatch=0, doc_range_mismatch=0. Exact.
Machine: shared linux sandbox; counts only.
Perturbation: --perturb wraps coordinator.EntryConfig.from_mapping so the default interval
reads 15 min -> doc_default_mismatch 0 -> doc_default_statements.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import dataclasses
import glob as _glob
import re
import sys
import time
from unittest import mock

PERTURB = "--perturb" in sys.argv
sys.path.insert(0, "tests")
sys.path.insert(0, ".")
from harness import FakeEntry, FakeHass  # noqa: E402
from custom_components.heatpump_optimizer import coordinator as co  # noqa: E402

cap = {}


class _Stop(Exception):
    pass


def _capture(self, hass, logger, **kw):
    cap.update(kw)
    raise _Stop


base = co.HeatPumpOptimizerCoordinator.__mro__[1]
patches = [mock.patch.object(base, "__init__", _capture)]
if PERTURB:
    real = co.EntryConfig.from_mapping

    def _fifteen(m):
        return dataclasses.replace(real(m), optimization_interval=15)
    patches.append(mock.patch.object(co.EntryConfig, "from_mapping", staticmethod(_fifteen)))
for p in patches:
    p.start()
try:
    co.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry({}, {}))
except _Stop:
    pass
for p in patches:
    p.stop()
minutes = cap["update_interval"].total_seconds() / 60

docs = {p: open(p).read() for p in ["README.md"] + sorted(_glob.glob("docs/*.md"))}
pats = [r"optimization interval\W+(\d+) minutes by default", r"optimization interval \((\d+) minutes by default\)",
        r"\((\d+) minutes by default\), the coordinator", r"every optimization interval \(default (\d+) min\)",
        r"\| Recalculate every \| (\d+) min \|", r"at the default (\d+)\s"]
stmts = []
for path, t in docs.items():
    flat = re.sub(r"\s+", " ", t)
    for pat in pats:
        for m in re.finditer(pat, flat, re.I):
            stmts.append((path, int(m.group(1)), m.group(0)[:70]))
mismatch = [s for s in stmts if s[1] != minutes]

# selector range from the production config flow's field table
src = ast.parse(open("custom_components/heatpump_optimizer/config_flow.py").read())
sel = None
for n in ast.walk(src):
    if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "_F" and len(n.args) > 2 and \
            getattr(n.args[1], "id", None) == "CONF_OPTIMIZATION_INTERVAL":
        num = n.args[3]
        sel = tuple(a.value for a in num.args[:3])
ranges = []
for path, t in docs.items():
    for m in re.finditer(r"\| Recalculate every \| \d+ min \| (\d+)–(\d+), (\d+) steps", t):
        ranges.append((path, tuple(int(x) for x in m.groups())))
range_mismatch = [r for r in ranges if r[1] != sel]

print(f"# baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 perturb={PERTURB}")
for s in stmts:
    print("STATEMENT", *s)
for s in mismatch:
    print("MISMATCH", *s)
print("SELECTOR", sel, "DOC_RANGES", ranges)
print(f"RESULT update_interval_min={minutes:g}")
print(f"RESULT doc_default_statements={len(stmts)}")
print(f"RESULT doc_default_mismatch={len(mismatch)}")
print(f"RESULT doc_range_statements={len(ranges)}")
print(f"RESULT doc_range_mismatch={len(range_mismatch)}")
print(f"RESULT thread_factor={time.process_time() / (time.thread_time() or 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
except Exception:
    print("RESULT swapins=na")
