"""Reviewer's probe: raw-Store routes, one planted module set per route, read by the real _boundary_sites (lifted by AST)."""
import ast, tempfile, sys
from pathlib import Path
src = ast.parse(Path("tests/finite_boundary.py").read_text())
keep = [n for n in src.body if (isinstance(n, ast.FunctionDef) and n.name == "_boundary_sites") or
        (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("_QUARANTINE_CLASSES",))]
from pathlib import Path as P
import os
sys.path[:0]=["tests/hastub","tests","custom_components"]
from heatpump_optimizer import store as _store
from heatpump_optimizer.store import QuarantiningStore
PKG = P("custom_components/heatpump_optimizer").resolve(); ROOT = P(".").resolve()
g = {"ast": ast, "Path": P, "PKG": PKG, "ROOT": ROOT, "_store": _store, "QuarantiningStore": QuarantiningStore}
for d in []:
    if isinstance(d, ast.Assign) and d.lineno < keep[0].lineno:
        try: exec(compile(ast.Module([d], []), "fb", "exec"), g)
        except Exception: pass
exec(compile(ast.Module(keep, []), "fb", "exec"), g)
H = "from homeassistant.helpers.storage import Store\n"
C = "X = %s(None, 1, 'a')\n"
R = {
 "control bare": {"a": H + C % "Store"},
 "import alias re-imported from a sibling": {"compat": "from homeassistant.helpers.storage import Store as _S\n", "a": "from .compat import _S\n" + C % "_S"},
 "assignment alias re-imported from a sibling": {"compat": H + "RawStore = Store\n", "a": "from .compat import RawStore\n" + C % "RawStore"},
 "assignment alias read off its module": {"compat": H + "RawStore = Store\n", "a": "from . import compat\n" + C % "compat.RawStore"},
 "subclass of a re-imported alias": {"compat": "from homeassistant.helpers.storage import Store as _S\n", "a": "from .compat import _S\nclass _R(_S):\n    pass\n" + C % "_R"},
 "class/instance attribute alias": {"a": H + "class K:\n    cls = Store\n    def f(self):\n        return self.cls(None, 1, 'a')\n"},
 "self attribute alias": {"a": H + "class K:\n    def __init__(self):\n        self._s = Store\n    def f(self):\n        return self._s(None, 1, 'a')\n"},
 "tuple assignment alias": {"a": H + "S, T = Store, 1\n" + C % "S"},
 "conditional alias": {"a": H + "S = Store if True else None\n" + C % "S"},
 "parameter default": {"a": H + "def f(cls=Store):\n    return cls(None, 1, 'a')\n"},
 "partial": {"a": H + "from functools import partial\n" + "X = partial(Store, None, 1)('a')\n"},
 "getattr": {"a": "from homeassistant.helpers import storage\nX = getattr(storage, 'Store')(None, 1, 'a')\n"},
 "typing.cast / parenthesised if-exp callee": {"a": H + "X = (Store or None)(None, 1, 'a')\n"},
 "subclass named like a quarantine class": {"a": H + "class QuarantiningStore(Store):\n    pass\n" + C % "QuarantiningStore"},
 "subclass defined in a function": {"a": H + "def f():\n    class _L(Store):\n        pass\n    return _L(None, 1, 'a')\n"},
 "subclass alias": {"a": H + "class _L(Store):\n    pass\n_M = _L\n" + C % "_M"},
}
for name, mods in R.items():
    with tempfile.TemporaryDirectory() as td:
        pk = P(td)/"pkg"; pk.mkdir()
        for m, s in mods.items(): (pk/f"{m}.py").write_text(s)
        try: q, r = g["_boundary_sites"](pk, P(td))
        except TypeError:
            g["PKG"], g["ROOT"] = pk, P(td); q, r = g["_boundary_sites"]()
        print(f"{'listed' if r else 'MISSED'}  {name}  raw={r} quarantined={q}")
