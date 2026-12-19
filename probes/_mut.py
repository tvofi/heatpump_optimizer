"""Shared in-memory mutant loader for the batch1 probes. Never writes the tree.

load(relpath, line, old, new) -> a fresh module object compiled from the
production source with exactly line ``line`` (1-based) replaced; the line text
must equal ``old`` or it raises. ``new=None`` returns the pristine source
compiled the same way (so both arms share the loader).
"""
import os
import sys
import types

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

if "tests/hastub" not in sys.path:
    sys.path.insert(0, "tests/hastub")
if "custom_components" not in sys.path:
    sys.path.insert(0, "custom_components")

_n = 0


def load(relpath, line, old, new):
    global _n
    with open(relpath, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    if lines[line - 1] != old:
        raise SystemExit(f"line {line} of {relpath} is {lines[line-1]!r}, expected {old!r}")
    if new is not None:
        lines[line - 1] = new
    src = "\n".join(lines)
    _n += 1
    base = os.path.splitext(os.path.basename(relpath))[0]
    name = f"heatpump_optimizer._probe_{base}_{_n}"
    mod = types.ModuleType(name)
    mod.__file__ = os.path.abspath(relpath)
    mod.__package__ = "heatpump_optimizer"
    sys.modules[name] = mod
    exec(compile(src, relpath, "exec"), mod.__dict__)
    return mod
