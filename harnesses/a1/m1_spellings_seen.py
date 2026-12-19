#!/usr/bin/env python3
"""R12 D7 M1 non-findings: spellings the floor counters DO see (or exclude by design).

Metric: per spelling, whether structure.py's own decision function counts the
planted row on a temp copy of the integration -- seen=1 / seen=0:
  dead symbol   ``structure.is_dead_symbol`` over ``bound_references``
  dead member   ``structure.dead_members`` (dead list)
  private reach ``structure.private_reach_sites`` over ``CoordinatorRoles``
  import cycle  ``structure.import_cycle_modules``
  unused import ``structure.unloaded_package_imports``
Every spelling below is expected seen=1 unless its line says ``expect=0``
(excluded by the counter's documented definition).

Run: PYTHONPATH=tests/hastub python3 harnesses/m1_spellings_seen.py
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; tolerance 0; temp copies only.
"""
import os

for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")

import shutil  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tests"))
import structure as S  # noqa: E402

PKG_REL = Path("custom_components") / "heatpump_optimizer"
TC = ("from __future__ import annotations\n\nfrom typing import TYPE_CHECKING, Any\n\n"
      "if TYPE_CHECKING:\n    from .coordinator import HeatPumpOptimizerCoordinator\n\n")
CLS = ('class RunTally:\n    def __init__(self) -> None:\n        self.total = 0.0\n\n'
       '    def rounded_total(self) -> float:\n        return round(self.total, 3)\n')


def with_tree(files: dict, fn):
    tmp = Path(tempfile.mkdtemp(prefix="m1seen-"))
    src, dst = ROOT / PKG_REL, tmp / PKG_REL
    for p in src.rglob("*.py"):
        q = dst / p.relative_to(src)
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, q)
    for rel, text in files.items():
        (dst / rel).write_text(text)
    saved = S.REPO_ROOT, S.PACKAGE_DIR
    S.REPO_ROOT, S.PACKAGE_DIR = tmp, dst
    try:
        return fn(S.module_trees())
    finally:
        S.REPO_ROOT, S.PACKAGE_DIR = saved
        shutil.rmtree(tmp, ignore_errors=True)


def dead_symbol(name):
    def f(trees):
        b = S.bound_references(trees)
        return int(S.is_dead_symbol((str(PKG_REL / "plant_x.py"), name), b, set()))
    return f


def dead_member(cls, name):
    def f(trees):
        dead, _nk = S.dead_members(S.Package(trees))
        return int(any(d[1] == cls and d[2] == name for d in dead))
    return f


def reach(trees):
    return int(any("plant_x" in r[0] for r in S.private_reach_sites(S.CoordinatorRoles(S.Package(trees)))))


def cycle(trees):
    return int(any("plant_x" in m for g in S.import_cycle_modules(trees) for m in g))


def unused(trees):
    return int(any("plant_x" in r[0] for r in S.unloaded_package_imports(trees)))


SPELLINGS = [
    # dead_top_level_symbols
    ("dead_top/plain_dead_function", 1, {"plant_x.py": "def _old_cap_kw(a):\n    return a\n"}, dead_symbol("_old_cap_kw")),
    ("dead_top/listed_only_in___all__", 1, {"plant_x.py": '__all__ = ["_old_cap_kw"]\n\n\ndef _old_cap_kw(a):\n    return a\n'}, dead_symbol("_old_cap_kw")),
    ("dead_top/only_self_recursive", 1, {"plant_x.py": "def _old_cap_kw(a):\n    return _old_cap_kw(a - 1) if a else 0\n"}, dead_symbol("_old_cap_kw")),
    ("dead_top/only_named_in_a_string", 1, {"plant_x.py": 'def _old_cap_kw(a):\n    return a\n\n\nNAME = "_old_cap_kw"\n'}, dead_symbol("_old_cap_kw")),
    ("dead_top/reexported_by_import_only", 1, {"plant_x.py": "def _old_cap_kw(a):\n    return a\n",
                                               "plant_y.py": "from .plant_x import _old_cap_kw\n"}, dead_symbol("_old_cap_kw")),
    ("dead_top/name_read_as_untyped_attribute expect=0 (documented arm 4)", 0,
     {"plant_x.py": "def summary(a):\n    return a\n", "plant_y.py": "def f(o):\n    return o.summary()\n"}, dead_symbol("summary")),
    ("dead_top/string_annotation_only (over-report, not a hole)", 1,
     {"plant_x.py": 'class Stale:\n    pass\n\n\ndef f(x: "Stale") -> None:\n    return None\n'}, dead_symbol("Stale")),
    # dead_methods
    ("dead_methods/plain_dead_method", 1, {"plant_x.py": CLS}, dead_member("RunTally", "rounded_total")),
    ("dead_methods/only_from_own_body", 1, {"plant_x.py": CLS.replace("return round(self.total, 3)", "return self.rounded_total() if self.total < 0 else round(self.total, 3)")},
     dead_member("RunTally", "rounded_total")),
    ("dead_methods/only_from_another_dead_member", 1, {"plant_x.py": CLS + "\n    def _describe_total(self) -> str:\n        return str(self.rounded_total())\n"},
     dead_member("RunTally", "rounded_total")),
    ("dead_methods/property_dead", 1, {"plant_x.py": CLS.replace("    def rounded_total", "    @property\n    def rounded_total")},
     dead_member("RunTally", "rounded_total")),
    ("dead_methods/named_only_in_getattr_of_variable (over-report)", 1,
     {"plant_x.py": CLS + "\n\ndef f(t, n):\n    return getattr(t, n)()\n"}, dead_member("RunTally", "rounded_total")),
    ("dead_methods/reached_from_dead_module_function expect=0 (module-level fn is a root)", 0,
     {"plant_x.py": CLS + "\n\ndef _unused(t: RunTally) -> float:\n    return t.rounded_total()\n"}, dead_member("RunTally", "rounded_total")),
    # coordinator_private_reach
    ("private_reach/annotated_param_read", 1, {"plant_x.py": TC + "def f(c: HeatPumpOptimizerCoordinator):\n    return c._prices\n"}, reach),
    ("private_reach/runtime_data_alias", 1, {"plant_x.py": TC + "def f(entry):\n    c = entry.runtime_data\n    return c._prices\n"}, reach),
    ("private_reach/walrus_alias", 1, {"plant_x.py": TC + "def f(entry):\n    if (c := entry.runtime_data):\n        return c._prices\n"}, reach),
    ("private_reach/getattr_literal", 1, {"plant_x.py": TC + 'def f(c: HeatPumpOptimizerCoordinator):\n    return getattr(c, "_prices", None)\n'}, reach),
    ("private_reach/setattr_literal", 1, {"plant_x.py": TC + 'def f(c: HeatPumpOptimizerCoordinator):\n    setattr(c, "_prices", [])\n'}, reach),
    ("private_reach/inplace_mutation", 1, {"plant_x.py": TC + "def f(c: HeatPumpOptimizerCoordinator):\n    c._prices.append({})\n"}, reach),
    ("private_reach/ctx_hop_then_private", 1, {"plant_x.py": TC + "def f(c: HeatPumpOptimizerCoordinator):\n    ctx = c._ctx\n    return ctx._config\n"}, reach),
    ("private_reach/closure_in_foreign_fn", 1, {"plant_x.py": TC + "def f(c: HeatPumpOptimizerCoordinator):\n    def g():\n        return c._prices\n    return g\n"}, reach),
    ("private_reach/passed_positionally_to_helper", 1, {"plant_x.py": TC + "def _h(x):\n    return x._prices\n\n\ndef f(c: HeatPumpOptimizerCoordinator):\n    return _h(c)\n"}, reach),
    ("private_reach/passed_by_keyword", 1, {"plant_x.py": TC + "def _h(x=None):\n    return x._prices\n\n\ndef f(c: HeatPumpOptimizerCoordinator):\n    return _h(x=c)\n"}, reach),
    ("private_reach/stored_on_self_then_read", 1, {"plant_x.py": TC + "class Holder:\n    def __init__(self, c: HeatPumpOptimizerCoordinator):\n        self._c = c\n\n    def peek(self):\n        return self._c._prices\n"}, reach),
    # import_cycle_modules
    ("import_cycle/module_level_pair", 1, {"plant_x.py": "from .plant_y import g\n", "plant_y.py": "from .plant_x import *\n\n\ndef g():\n    return 1\n"}, cycle),
    ("import_cycle/function_scope_import", 1, {"plant_x.py": "from .plant_y import g\n", "plant_y.py": "def g():\n    from .plant_x import g as _g\n    return 1\n"}, cycle),
    ("import_cycle/from_dot_import_module", 1, {"plant_x.py": "from . import plant_y\n", "plant_y.py": "from . import plant_x\n"}, cycle),
    ("import_cycle/try_except_import", 1, {"plant_x.py": "from .plant_y import g\n", "plant_y.py": "try:\n    from .plant_x import f\nexcept ImportError:\n    f = None\n\n\ndef g():\n    return 1\n"}, cycle),
    ("import_cycle/type_checking_else_branch", 1, {"plant_x.py": "from .plant_y import g\n", "plant_y.py": "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    pass\nelse:\n    from .plant_x import f\n\n\ndef g():\n    return 1\n"}, cycle),
    ("import_cycle/if_not_type_checking", 1, {"plant_x.py": "from .plant_y import g\n", "plant_y.py": "import typing\nif not typing.TYPE_CHECKING:\n    from .plant_x import f\n\n\ndef g():\n    return 1\n"}, cycle),
    ("import_cycle/type_checking_only expect=0 (documented: never runs)", 0, {"plant_x.py": "from .plant_y import g\n", "plant_y.py": "import typing\nif typing.TYPE_CHECKING:\n    from .plant_x import f\n\n\ndef g():\n    return 1\n"}, cycle),
    # unloaded_package_imports
    ("unloaded/plain_unused", 1, {"plant_x.py": "from .tariff import threshold\n"}, unused),
    ("unloaded/aliased_unused", 1, {"plant_x.py": "from .tariff import threshold as thr\n"}, unused),
    ("unloaded/function_scope_unused", 1, {"plant_x.py": "def f():\n    from .tariff import threshold\n    return 1\n"}, unused),
    ("unloaded/module_import_unused", 1, {"plant_x.py": "from . import tariff\n"}, unused),
    ("unloaded/stored_never_read", 1, {"plant_x.py": "from .tariff import threshold\nthreshold = None\n"}, unused),
    ("unloaded/reexported_to_a_user expect=0 (documented re-export)", 0, {"plant_x.py": "from .tariff import threshold\n", "plant_y.py": "from .plant_x import threshold\n\n\ndef f():\n    return threshold\n"}, unused),
]


def main() -> int:
    t0 = time.time()
    bad = 0
    for label, expect, files, fn in SPELLINGS:
        got = with_tree(files, fn)
        ok = got == expect
        bad += not ok
        print(f"RESULT seen[{label}]={got} expect={expect} {'ok' if ok else 'MISMATCH'}")
        sys.stdout.flush()
    print(f"RESULT mismatches={bad}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"# wall {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
