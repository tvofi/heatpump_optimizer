#!/usr/bin/env python3
"""D7 M1 hole: const_names_read sees `from .const import` and `const.X`; two runtime spellings escape.

Metric: structure.py const_modules_over_50 (modules whose const_names_read() exceeds CONST_FANOUT_LIMIT), and
services.py's own const_names_read(), on a temp copy where services.py (50 names at the baseline, at the limit)
takes ONE more .const name, CONF_X below, used once at module level, spelled:
  relative   from .const import CONF_X                                   (control: counted)
  binding    from . import const as _c ; _c.CONF_X                       (control: counted)
  absolute   from custom_components.heatpump_optimizer.const import CONF_X
  star       services.py's `from .const import (...)` rewritten `from .const import *` (+ CONF_X used)
Count key: len(const_names_read(services.py tree)).
Run (WT root): PYTHONPATH=tests/hastub python3 harnesses/m1_const_fanout_hole.py
Expected at 20d2f3a9e5: relative/binding 51 names, const_modules_over_50 5 (+1); absolute 50 (+0); star 1 name,
const_modules_over_50 4 (+0). Count-only, a few seconds.
"""
import ast, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m1_lib as L

WANT = {"const_modules_over_50"}
try:
    base = L.copy_tree("base")
    S = L.structure(base)
    svc = base / L.PKG / "services.py"
    read = S.const_names_read(ast.parse(svc.read_text()))
    consts = [n.target.id if isinstance(n, ast.AnnAssign) else n.targets[0].id
              for n in ast.parse((base / L.PKG / "const.py").read_text()).body
              if isinstance(n, (ast.Assign, ast.AnnAssign)) and isinstance(getattr(n, "target", None) or n.targets[0], ast.Name)]
    new = next(c for c in consts if c.isupper() and c not in read)
    print(f"RESULT arm=baseline services_names={len(read)} added_name={new}", L.readings(base, WANT))
    src = svc.read_text()
    tree = ast.parse(src)
    imp = next(n for n in tree.body if isinstance(n, ast.ImportFrom) and n.module == "const" and n.level == 1)
    lines = src.splitlines(keepends=True)
    tail = f"\n_PROBE = {new}\n"
    arms = {
        "relative": src + f"\nfrom .const import {new}  # noqa: E402\n" + tail,
        "binding": src + f"\nfrom . import const as _c  # noqa: E402\n\n_PROBE = _c.{new}\n",
        "absolute": src + f"\nfrom custom_components.heatpump_optimizer.const import {new}  # noqa: E402\n" + tail,
        "star": "".join(lines[:imp.lineno - 1]) + "from .const import *  # noqa: F403\n" + "".join(lines[imp.end_lineno:]) + tail,
    }
    for arm, text in arms.items():
        root = L.copy_tree(arm)
        (root / L.PKG / "services.py").write_text(text)
        S2 = L.structure(root)
        n = len(S2.const_names_read(ast.parse(text)))
        print(f"RESULT arm={arm} services_names={n}", L.readings(root, WANT))
finally:
    L.cleanup()
