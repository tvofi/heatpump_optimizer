#!/usr/bin/env python3
"""D10-s3 (round 13): config-entry class attributes that carry no type.

METRIC: class-level annotated fields (dataclass or Protocol) of the package named entry, config_entry or _entry
    whose annotation is Any, object or a bare ConfigEntry instead of HeatPumpOptimizerConfigEntry.
KEY: the delivered annotation, parsed from source; not a comment, a register row or a parameter name list.
RUN (export root; the mypy arms need the toolchain of tests/requirements-typing.txt):
    PYTHONPATH=tests/hastub D10_MYPY_PY=<typing venv>/bin/python $HOME/venv-ci/bin/python3 \
        dev/audit/rounds/round13/D10/s3/entry_attr_types.py
EXPECTED (exact): untyped_entry_attributes=4, after typing them 0; missed_misuse_as_shipped=4, missed_misuse_typed=0.
PERTURBATION: annotate the four fields HeatPumpOptimizerConfigEntry (done here in a temp copy): 4 -> 0, both numbers.
BASELINE: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. MACHINE: 4-vCPU Linux x86_64 cloud box.
Without D10_MYPY_PY only the source census runs. AppleDouble files (._*) are skipped: export debris, not tracked.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PKG = Path("custom_components/heatpump_optimizer")
NAMES = {"entry", "config_entry", "_entry"}
TYPED = "HeatPumpOptimizerConfigEntry"
LOOSE = {"Any", "typing.Any", "object", "ConfigEntry"}


def census(pkg):
    loose, typed = [], []
    for p in sorted(pkg.glob("*.py")):
        if p.name.startswith("._"):
            continue
        for cls in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            if not isinstance(cls, ast.ClassDef):
                continue
            for s in cls.body:
                if isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name) and s.target.id in NAMES:
                    ann = ast.unparse(s.annotation).strip("'\"")
                    core = {x.strip() for x in ann.split("|")} - {"None"}
                    (loose if core & LOOSE else typed).append((p.name, s.lineno, cls.name, s.target.id, ann))
    return loose, typed


def arm(root, sites, retype, probe):
    pkg = root / PKG
    pkg.parent.mkdir(parents=True)
    shutil.copytree(PKG, pkg, ignore=shutil.ignore_patterns("._*", "__pycache__"))
    for name in sorted({s[0] for s in sites}):
        p = pkg / name
        lines = p.read_text(encoding="utf-8").splitlines()
        tail = []
        for _, no, cls, field, _ in (s for s in sites if s[0] == name):
            if retype:
                was = lines[no - 1]
                new = f'"{TYPED} | None" = None' if "= None" in was else f'"{TYPED}"'  # a default keeps its None
                lines[no - 1] = re.sub(r":.*$", f": {new}", was)
            if probe:
                tail += [f"def _d10_probe_{cls}(held: {cls}) -> str:", f"    return str(held.{field}.no_such_attribute)"]
        if retype:
            tail = ["import typing as _d10_t", "if _d10_t.TYPE_CHECKING:",
                    f"    from .coordinator import {TYPED} as {TYPED}"] + tail
        p.write_text("\n".join(lines + tail) + "\n", encoding="utf-8")
    left = len(census(pkg)[0])
    return left, subprocess.Popen([os.environ["D10_MYPY_PY"], "-m", "mypy", "--strict", "--warn-unused-ignores", "--show-error-codes",
                        "--no-error-summary", "--no-incremental", "--cache-dir", os.devnull, "--python-version", "3.14",
                        str(PKG)], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def verdict(proc):
    out = proc.communicate()[0]
    if proc.returncode not in (0, 1):
        sys.exit(f"mypy failed ({proc.returncode}): {out[-1600:]}")
    errs = [x for x in out.splitlines() if ": error:" in x]
    seen = {x.split(":")[0]: x for x in errs if "no_such_attribute" in x}  # one per field's module (an optional field reports twice)
    return list(seen.values()), [x for x in errs if "no_such_attribute" not in x]


loose, typed = census(PKG)
for s in loose:
    print("UNTYPED %s:%d %s.%s: %s" % s)
for s in typed:
    print("TYPED   %s:%d %s.%s: %s" % s)
print(f"RESULT untyped_entry_attributes={len(loose)} count")
if os.environ.get("D10_MYPY_PY"):
    with tempfile.TemporaryDirectory() as t:
        jobs = {n: arm(Path(t) / n, loose, rt, pr)
                for n, rt, pr in (("shipped", False, True), ("typed", True, True), ("typed_noprobe", True, False))}
        for n, (left, proc) in jobs.items():
            hit, other = verdict(proc)
            print(f"ARM {n}: untyped left {left}; misuse reported {len(hit)}; other mypy errors {len(other)}")
            for x in hit + other[:10]:
                print("   ", x)
            print(f"RESULT untyped_entry_attributes_{n}={left} count")
            if n != "typed_noprobe":
                print(f"RESULT missed_misuse_{'as_shipped' if n == 'shipped' else n}={len(loose) - len(hit)} count")
            print(f"RESULT other_errors_{n}={len(other)} count", flush=True)
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(x.split()[1] for x in open("/proc/vmstat") if x.startswith("pswpin ")) + " count")
