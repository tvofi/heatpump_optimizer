# Review packet #4030
head: fda332325547cdce2e6a8581738d243c9ed68890
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143857802983 success
arch-score / arch-score id=143849901380 queued
arm id=143836174621 skipped
budget-raise-gate / budget-raise-gate id=143849901401 queued
cancel-superseded id=143836194362 success
codeql id=143849904355 skipped
codeql / Analyze (actions) id=143848078593 success
codeql / Analyze (javascript-typescript) id=143848078682 success
codeql / Analyze (python) id=143848078599 success
governance id=143849904616 skipped
governance / env-matrix id=143848078526 queued
governance / instrument-self-tests id=143848078512 in_progress
governance / policy-docs id=143848078557 queued
governance / record id=143848081304 skipped
governance / wave-script id=143848078818 queued
hassfest id=143849903609 skipped
hassfest / hassfest id=143848078711 success
kernel-points id=143849903663 skipped
prelude id=143836194883 success
tests id=143849903169 skipped
tests / briefs id=143848078657 success
tests / closure-scope id=143848078666 queued
tests / mutation id=143848078699 queued
tests / nightly-status id=143848078603 failure
validate id=143849904168 skipped
validate / validate-hacs id=143848078582 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 143848078512: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
NOTE body item 858bea11: R11-OUTSIDE-START-APPROACH
NOTE body item 20e3759e: dismissed:no roster group moves their readers
NOTE body item 36ccd8af: dismissed:built here
CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 dev/audit/harnesses/r11_arbiter_plant_alias.py --at <tree> --guard <guard> [--plant-alias]
             `dev/audit/harnesses/r11_arbiter_plant_alias.py` is in the tree at this head
  unverified git diff 57272cf769 89f06c576cfb384bf482a24bbb0789ca1f9d221c --stat
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git diff f0ef3c3481 89f06c576cfb384bf482a24bbb0789ca1f9d221c -- dev/audit/harnesses/features_freeze.py
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified PYTHONPATH=tests/hastub python3 plant_closure.py . --only seeds16.txt --list --json ext.json
             `plant_closure.py` does not look like a path in this tree
  unverified PYTHONPATH=tests/hastub:custom_components:tests python3 tests/<script>.py
             the path `tests/<script>.py` is a template or an expansion, not a literal
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tools/audit/archscore/score.py --diff 5b5d86ff38
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/derive_closures.sh --single tests/features_surface.py
             `tests/derive_closures.sh` is in the tree at this head

FIGURES: 7 resolved, 4 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/harnesses/features_freeze.py b/dev/audit/harnesses/features_freeze.py
index ead1c0a29c..9f9001da7f 100644
--- a/dev/audit/harnesses/features_freeze.py
+++ b/dev/audit/harnesses/features_freeze.py
@@ -23,10 +23,18 @@ rather than a convention:
    top-level binding of tests/features.py or of tests/plants.py (the shared
    fixture plants, R11-ARBITER-PLANT) is refused, naming what it binds: a
    fixture two scripts read is imported from tests/plants.py, never pasted.
-   A copy is the same name bound by the same text up to comments and layout
-   (`ast.dump`), whose globals mean the same thing in the seam script: each
-   global it reads that the seam script binds at top level is bound there by
-   an import of the same module attribute, or by another copy. A statement
+   A copy is the same name bound by the same text up to comments, layout
+   and import aliases (`ast.dump` after `canonical`), whose globals mean the
+   same thing in the seam script: a global read through an import is spelled
+   as that import's origin before comparing, in each file by its own
+   imports, an attribute read on it joined to one dotted name, so `_SaCoord`
+   and `Coord` imported from one module attribute are one name, as are
+   `pkg.mod.X` and `_m.X` under `import pkg.mod as _m`, and a name imported
+   from tests/plants.py is its bare name there; a name a file binds both by
+   an import and otherwise is compared as written, and one the seam script
+   binds nowhere as the reference files spell it;
+   each other global it reads that the seam script binds at top level is
+   bound there by another copy. A statement
    reading a helper the seam script wrote differently is the script's own
    and is not refused. The condition reads seam scripts only: a copy inside
    tests/features.py is growth, which condition 2 refuses.
@@ -81,6 +89,7 @@ mandate 6893738184 and pending owner confirmation.
 from __future__ import annotations
 
 import ast
+import copy
 import json
 import sys
 from pathlib import Path
@@ -220,6 +229,62 @@ def _import_origin(node: ast.Import | ast.ImportFrom, name: str) -> tuple:
     raise KeyError(name)
 
 
+def _origin_text(origin: tuple, plants_names: frozenset[str]) -> str:
+    """One import origin as a dotted name: `from a import b` and `import a.b`
+    are `a.b`; an attribute of tests/plants.py that file binds is its bare name."""
+    if len(origin) == 1:
+        return origin[0]
+    module, level, attr = origin
+    if (module, level) == (Path(PLANTS).stem, 0) and attr in plants_names:
+        return attr
+    return "." * level + (f"{module}." if module else "") + attr
+
+
+def import_names(tree: ast.Module, plants_names: frozenset[str] = frozenset()) -> dict[str, str]:
+    """Each name the file binds at top level only by imports of one origin,
+    mapped to that origin as `_origin_text` spells it. A name also bound by an
+    assignment or a def, or imported from two origins, is left out: which
+    binding a read meets then depends on the order of execution, so it is
+    compared as written."""
+    seen: dict[str, set[str | None]] = {}
+    for node in tree.body:
+        for name in _binds(node):
+            seen.setdefault(name, set()).add(
+                _origin_text(_import_origin(node, name), plants_names)
+                if isinstance(node, (ast.Import, ast.ImportFrom)) else None)
+    return {k: next(iter(v)) for k, v in seen.items() if len(v) == 1 and None not in v}
+
+
+class _Origins(ast.NodeTransformer):
+    """Spells each read of an import-bound global as its origin, and an
+    attribute read on it as one dotted name, so `X`, `_A.X` and `pkg.mod.X`
+    reading one module attribute dump alike."""
+
+    def __init__(self, reads: dict[str, str]):
+        self.reads = reads
+
+    def visit_Name(self, n: ast.Name) -> ast.AST:
+        if isinstance(n.ctx, ast.Load) and n.id in self.reads:
+            return ast.Name(id=self.reads[n.id], ctx=n.ctx)
+        return n
+
+    def visit_Attribute(self, n: ast.Attribute) -> ast.AST:
+        base = n.value
+        n.value = self.visit(base)
+        if n.value is not base and isinstance(n.value, ast.Name):
+            return ast.Name(id=f"{n.value.id}.{n.attr}", ctx=n.ctx)
+        return n
+
+
+def canonical(node: ast.stmt, imports: dict[str, str]) -> str:
+    """`ast.dump` of one top-level statement with every global it reads
+    through an import spelled as that import's origin (`import_names`)."""
+    reads = _global_reads(node) & imports.keys()
+    if not reads:
+        return ast.dump(node)
+    return ast.dump(_Origins({k: imports[k] for k in reads}).visit(copy.deepcopy(node)))
+
+
 def copies(seam_tree: ast.Module, reference: list[ast.Module], plants_names: frozenset[str] = frozenset()
            ) -> list[ast.stmt]:
     """The top-level statements of a seam script that condition 4 refuses,
@@ -227,24 +292,34 @@ def copies(seam_tree: ast.Module, reference: list[ast.Module], plants_names: fro
     is_import = lambda n: isinstance(n, (ast.Import, ast.ImportFrom))  # noqa: E731
     texts: dict[str, set[str]] = {}
     origins: dict[str, set[tuple]] = {}
+    spelled: dict[str, set[str]] = {}
     for tree in reference:
+        imports = import_names(tree, plants_names)
+        for name, origin in imports.items():
+            spelled.setdefault(name, set()).add(origin)
         for node in tree.body:
             for name in _binds(node):
                 if is_import(node):
                     origins.setdefault(name, set()).add(_import_origin(node, name))
                 else:
-                    texts.setdefault(name, set()).add(ast.dump(node))
+                    texts.setdefault(name, set()).add(canonical(node, imports))
     plants_module = Path(PLANTS).stem
+    seam_imports = import_names(seam_tree, plants_names)
     top: dict[str, list[ast.stmt]] = {}
     for node in seam_tree.body:
         for name in _binds(node):
             top.setdefault(name, []).append(node)
+    # A global the seam script binds nowhere reads as the reference files spell it.
+    spelling = {name: next(iter(o)) for name, o in spelled.items() if len(o) == 1 and name not in top}
+    spelling.update(seam_imports)
     same = {id(n): n for n in seam_tree.body
-            if not is_import(n) and any(ast.dump(n) in texts.get(b, ()) for b in _binds(n))}
+            if not is_import(n) and any(canonical(n, spelling) in texts.get(b, ()) for b in _binds(n))}
 
     def resolves(binding: ast.stmt, name: str) -> bool:
         if not is_import(binding):
             return id(binding) in same
+        if name in seam_imports:  # spelled as its origin, so the text comparison compared it
+            return True
         origin = _import_origin(binding, name)
         return origin in origins.get(name, ()) or (origin == (plants_module, 0, name) and name in plants_names)
 
diff --git a/dev/audit/harnesses/r11_arbiter_plant_alias.py b/dev/audit/harnesses/r11_arbiter_plant_alias.py
new file mode 100644
index 0000000000..843fab5c78
--- /dev/null
+++ b/dev/audit/harnesses/r11_arbiter_plant_alias.py
@@ -0,0 +1,82 @@
+#!/usr/bin/env python3
+"""The copy guard across import aliases (group R11-ARBITER-PLANT, phase 2; features_freeze.py condition 4).
+
+Metric: the `copy:` refusals `features_freeze.tree_refusals` prints for the tree at --at, by the guard as it
+stands at --guard; with --plant-alias, also those of the same tree with tests/plants.py's `_t2_coord` appended
+to tests/features_plan.py through three seam aliases (control A, as #3907's head wrote it).
+Run:      python3 dev/audit/harnesses/r11_arbiter_plant_alias.py --at SHA --guard SHA [--plant-alias]
+          (from the repository root; each SHA is read by `git archive`, the working tree is not read)
+Expected: guard at this group's head, tree at its merge base: _dhw_ctx and _hsr_opt refused; tree at the head:
+          none; control A at the head: _t2_coord refused.
+Null:     the guard at the merge base, on the same trees, refuses none of them (the text rule the group replaces).
+Baseline: the merge base of the pull request that lands this file.
+"""
+import argparse
+import importlib.util
+import io
+import json
+import subprocess
+import sys
+import tarfile
+import tempfile
+from pathlib import Path
+
+GUARD = "dev/audit/harnesses/features_freeze.py"
+ALIASES = ("\n\nfrom harness import FakeEntry as _FfzEntry\n"
+           "from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _FfzCoord\n"
+           "from plants import _T2_DATA as _FFZ_T2\n\n\n")
+
+
+def tree(sha: str, dest: Path) -> None:
+    """The files the guard reads, at `sha`, under `dest`."""
+    blob = subprocess.run(["git", "archive", sha, "tests", "custom_components/heatpump_optimizer/manifest.json"],
+                          check=True, capture_output=True).stdout
+    with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
+        tar.extractall(dest, filter="data")
+
+
+def guard(sha: str, root: Path):
+    """features_freeze.py as it stands at `sha`, loaded over the tree at `root`."""
+    path = root / GUARD
+    path.parent.mkdir(parents=True, exist_ok=True)
+    path.write_text(subprocess.run(["git", "show", f"{sha}:{GUARD}"], check=True, capture_output=True,
+                                   text=True).stdout)
+    spec = importlib.util.spec_from_file_location(f"ffz_{sha}", path)
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def planted(mod, root: Path) -> list[str]:
+    """Control A: `_t2_coord` re-spelled through seam aliases, appended to the plan seam script."""
+    import ast
+    plants = (root / mod.PLANTS).read_text()
+    (node,) = [n for n in ast.parse(plants).body if isinstance(n, ast.FunctionDef) and n.name == "_t2_coord"]
+    src = "".join(plants.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
+    text = ALIASES + (src.replace("HeatPumpOptimizerCoordinator(", "_FfzCoord(").replace("FakeEntry(", "_FfzEntry(")
+                      .replace("_T2_DATA", "_FFZ_T2"))
+    seams = {str(p.relative_to(root)): p.read_text() for p in sorted((root / "tests").glob("features_*.py"))}
+    seams["tests/features_plan.py"] += text
+    return mod.refusals((root / mod.FROZEN_SCRIPT).read_text(), json.loads((root / mod.MANIFEST).read_text()),
+                        seams, plants_source=plants)
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--at", required=True)
+    ap.add_argument("--guard", required=True)
+    ap.add_argument("--plant-alias", action="store_true")
+    a = ap.parse_args()
+    with tempfile.TemporaryDirectory() as tmp:
+        root = Path(tmp)
+        tree(a.at, root)
+        mod = guard(a.guard, root)
+        out = planted(mod, root) if a.plant_alias else mod.tree_refusals(root)
+    copies = sorted(r.split(",")[0].split(" binds ")[1] for r in out if r.startswith("copy:"))
+    print(f"RESULT at={a.at[:10]} guard={a.guard[:10]} plant_alias={int(a.plant_alias)} "
+          f"copies={len(copies)} names={','.join(copies) or '-'} other_refusals={len(out) - len(copies)}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/programme/delivery/4030.md b/dev/programme/delivery/4030.md
new file mode 100644
index 0000000000..b39aa1586f
--- /dev/null
+++ b/dev/programme/delivery/4030.md
@@ -0,0 +1 @@
+- [#4030](https://github.com/tvofi/heatpump_optimizer/pull/4030) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
diff --git a/tests/closures.json b/tests/closures.json
index 21baba1895..7663963ccd 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -3390,6 +3390,7 @@
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/features_surface.py",
    "tests/fixtures/tuya_heat_pump_000004k4z6.json",
+   "tests/golden.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
@@ -5747,6 +5748,7 @@
    "dev/audit/harnesses/r11_actuation_lost_writes.py",
    "dev/audit/harnesses/r11_actuation_ported.py",
    "dev/audit/harnesses/r11_advisor_measures.py",
+   "dev/audit/harnesses/r11_arbiter_plant_alias.py",
    "dev/audit/harnesses/r11_card_pipe_hit.mjs",
    "dev/audit/harnesses/r11_carry_d0_continuation_sweep.py",
    "dev/audit/harnesses/r11_comments_production_reconcile.py",
diff --git a/tests/entities.py b/tests/entities.py
index 7869d3641f..c4b873946a 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -45701,22 +45701,104 @@ _ffz_c = {
     "own K": _ffz_copies("K = 2" + _FFZ_F),
     "copied K": _ffz_copies("K = 1" + _FFZ_F),
     "K from elsewhere": _ffz_copies("from other import K" + _FFZ_F),
-    "the frozen file's import": _ffz_copies("from other import K" + _FFZ_F, frozen="from other import K\n",
-                                            plants="def f():\n    return K\n"),
+    "the frozen file's import": _ffz_copies("from other import K" + _FFZ_F, frozen="from other import K" + _FFZ_F,
+                                            plants="J = 0\n"),
+    "an alias of the frozen file's import": _ffz_copies("from other import K as J\n\n\ndef f():\n    return J\n",
+                                                        frozen="from other import K" + _FFZ_F, plants="J = 0\n"),
+    "an alias of a plants name": _ffz_copies("from plants import K as J\n\n\ndef f():\n    return J\n"),
+    "K assigned under another name": _ffz_copies("J = 1\n\n\ndef f():\n    return J\n"),
     "K unbound": _ffz_copies(_FFZ_F),
     "f rewritten": _ffz_copies("K = 1\n\n\ndef f():\n    return K + 0\n"),
     "comments and layout": _ffz_copies("K = 1  # one\n\n\ndef f():  # the same\n\n    return (K)\n"),
 }
 R.check(
     "null control (copy, the resolution rule): a same-text def is a copy when the global it reads is "
-    "imported from tests/plants.py, imported as tests/features.py imports it, copied beside it or bound "
-    "nowhere; it is the script's own when that global is bound differently or the def's text differs",
+    "imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, "
+    "copied beside it or bound nowhere; it is the script's own when that global is bound differently, "
+    "by an assignment under another name included, or the def's text differs",
     _ffz_c == {"import from plants": ["f"], "own K": [], "copied K": ["K", "f"], "K from elsewhere": [],
-               "the frozen file's import": ["f"], "K unbound": ["f"], "f rewritten": ["K"],
+               "the frozen file's import": ["f"], "an alias of the frozen file's import": ["f"],
+               "an alias of a plants name": ["f"], "K assigned under another name": [],
+               "K unbound": ["f"], "f rewritten": ["K"],
                "comments and layout": ["K", "f"]},
     str(_ffz_c),
 )
 
+# Control A (R11-ARBITER-PLANT phase 2): tests/plants.py's `_t2_coord` re-spelled
+# through seam aliases, as #3907's head wrote it in the plan seam script, is a
+# copy; the text rule alone read it as the script's own.
+_ffz_t2_src = _ffz_stmt(_FFZ_PLANTS, "_t2_coord")[2]
+_ffz_t2_alias = ("\n\nfrom harness import FakeEntry as _FfzEntry  # noqa: E402\n"
+                 "from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _FfzCoord  # noqa: E402\n"
+                 "from plants import _T2_DATA as _FFZ_T2  # noqa: E402\n\n\n"
+                 + _ffz_t2_src.replace("HeatPumpOptimizerCoordinator(", "_FfzCoord(")
+                 .replace("FakeEntry(", "_FfzEntry(").replace("_T2_DATA", "_FFZ_T2"))
+_ffz_r_alias = _ffz.refusals(_FFZ_SRC, _FFZ_MAN, {_FFZ_PLAN_PATH: _FFZ_PLAN + _ffz_t2_alias},
+                             plants_source=_FFZ_PLANTS)
+# Control B: the same def reading a name the seam script binds by assignment
+# in place of the plants import is the script's own.
+_ffz_t2_own = ("\n\n_FFZ_T2 = dict()\n\n\n" + _ffz_t2_src.replace("_T2_DATA", "_FFZ_T2"))
+_ffz_r_own = _ffz.refusals(_FFZ_SRC, _FFZ_MAN, {_FFZ_PLAN_PATH: _FFZ_PLAN + _ffz_t2_own},
+                           plants_source=_FFZ_PLANTS)
+R.check(
+    "null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with "
+    "every global it reads imported under another alias is refused by name; reading a name the script "
+    "binds by assignment instead, it is the script's own",
+    "_FFZ_T2" in _ffz_t2_alias and "_FfzCoord(" in _ffz_t2_alias and "_FfzEntry(" in _ffz_t2_alias
+    and len(_ffz_r_alias) == 1 and " binds _t2_coord," in _ffz_r_alias[0]
+    and _ffz_r_own == [],
+    f"{_ffz_r_alias} {_ffz_r_own}"[:900],
+)
+
+# The canonicaliser's input domain. Each pair of the four import spellings of a
+# module attribute is driven, at the same origin and at another. A same-text def
+# is a copy exactly when its spelling resolves to the frozen file's origin. A name
+# bound twice in one file, by an import and an assignment, is compared as written.
+_FFZ_FORMS = {
+    "from": ("from {m} import X\n", "X()"),
+    "from-as": ("from {m} import X as _A{i}\n", "_A{i}()"),
+    "module": ("import {m}\n", "{m}.X()"),
+    "module-as": ("import {m} as _M{i}\n", "_M{i}.X()"),
+}
+
+
+def _ffz_form(form, module, i):
+    imp, call = _FFZ_FORMS[form]
+    return imp.format(m=module, i=i) + "\n\ndef f():\n    return " + call.format(m=module, i=i) + "\n"
+
+
+_ffz_grid = {}
+for _ffz_rf in _FFZ_FORMS:
+    for _ffz_sf in _FFZ_FORMS:
+        for _ffz_mod in ("pkg.mod", "pkg.other"):
+            _ffz_got = _ffz_copies(_ffz_form(_ffz_sf, _ffz_mod, 2), frozen=_ffz_form(_ffz_rf, "pkg.mod", 1),
+                                   plants="J = 0\n")
+            _ffz_grid[(_ffz_rf, _ffz_sf, _ffz_mod)] = _ffz_got
+_ffz_want = {k: (["f"] if k[2] == "pkg.mod" else []) for k in _ffz_grid}
+_ffz_edge = {
+    "relative": _ffz_copies("from .mod import X as Y\n\n\ndef f():\n    return Y()\n",
+                            frozen="from .mod import X\n\n\ndef f():\n    return X()\n", plants="J = 0\n"),
+    "relative, another level": _ffz_copies("from ..mod import X\n\n\ndef f():\n    return X()\n",
+                                           frozen="from .mod import X\n\n\ndef f():\n    return X()\n",
+                                           plants="J = 0\n"),
+    "a parameter of the import's name": _ffz_copies(
+        "from b import X\n\n\ndef f(X):\n    return X\n",
+        frozen="from a import X\n\n\ndef f(X):\n    return X\n", plants="J = 0\n"),
+    "a name imported and assigned": _ffz_copies(
+        "from a import X as Y\n\n\ndef f():\n    return Y\n",
+        frozen="from a import X\nX = 1\n\n\ndef f():\n    return X\n", plants="J = 0\n"),
+}
+R.check(
+    f"null control (copy, the import forms): over {len(_ffz_grid)} pairs of a frozen-file and a seam "
+    "spelling of one module attribute or another, a same-text def is a copy exactly when both resolve "
+    "to one origin; a relative import matches at its own level only, a parameter "
+    "shadowing the import is the def's own name, and a name a file also assigns is compared as written",
+    len(_ffz_grid) == 32 and _ffz_grid == _ffz_want
+    and _ffz_edge == {"relative": ["f"], "relative, another level": [],
+                      "a parameter of the import's name": ["f"], "a name imported and assigned": []},
+    str({k: v for k, v in _ffz_grid.items() if v != _ffz_want[k]})[:600] + " " + str(_ffz_edge),
+)
+
 # `tree_refusals` is what reads tests/plants.py: a scratch tree whose seam script
 # copies a binding only that file holds is refused with it, and held without it.
 import tempfile as _ffz_tempfile  # noqa: E402
diff --git a/tests/features.py b/tests/features.py
index 1400b30f96..2166c75b49 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -141,7 +141,11 @@ from plants import (  # noqa: E402 -- R11-ARBITER-PLANT: the shared fixture plan
     _PA_T0,
     _PA_TUYA,
     _PaCoord,
+    _R11AR_BASE,
+    _R11AR_FOUR,
+    _R11AR_IDS,
     _R11AR_T0,
+    _R11AR_TUYA,
     _R9F13_NOW,
     _SA_T0,
     _T2_DATA,
@@ -150,14 +154,17 @@ from plants import (  # noqa: E402 -- R11-ARBITER-PLANT: the shared fixture plan
     _cp_coord,
     _cp_sysid_cycle,
     _ct_params,
+    _dhw_ctx,
     _ds_pkg,
     _ds_plan,
     _fb_draw_kw,
     _fb_sim,
+    _hsr_opt,
     _mr_now,
     _mr_pass,
     _mr_plain,
     _pa_dhw,
+    _pa_enter_off,
     _pa_heat,
     _pa_own,
     _pa_result,
@@ -165,7 +172,19 @@ from plants import (  # noqa: E402 -- R11-ARBITER-PLANT: the shared fixture plan
     _pa_settled,
     _pa_space,
     _pa_turn_off,
+    _pa_unload,
+    _r11ar_config,
+    _r11ar_coord,
+    _r11ar_cycle,
+    _r11ar_drive,
+    _r11ar_hass,
+    _r11ar_key,
+    _r11ar_n,
+    _r11ar_ok,
     _r11ar_plan,
+    _r11ar_settle,
+    _r11ar_states,
+    _r11ar_try,
     _r9f13_inline,
     _r9f13_make,
     _sh_inputs,
@@ -250,19 +269,6 @@ def _dhw_horizon(*, prices, outdoor, n, dt, step_hours=None, state=None,
 from dataclasses import replace as _dhw_store_with  # noqa: E402
 
 
-def _dhw_ctx(*, prices, outdoor, n, dt, c_dhw, p_dhw_max, params,
-             min_run_power=0.1, max_lead_steps=24, humidity=None,
-             import_prices=None, tank_exo_kw=None):
-    """The DHW planners' shared record for direct calls (#1776). The floor
-    repair ranks at ``import_prices``, defaulting to the same series. The
-    store is ``params``' own (its UA and limits) at capacity ``c_dhw``."""
-    return _DhwPlanContext(
-        prices=prices, import_prices=prices if import_prices is None
-        else import_prices,
-        outdoor_temps=outdoor, humidity=humidity,
-        n_steps=n, dt=dt, store=_dhw_store_with(params.dhw_store, capacity_kwh_per_c=c_dhw),
-        p_dhw_max=p_dhw_max, min_run_power=min_run_power,
-        max_lead_steps=max_lead_steps, tank_exo_kw=tank_exo_kw)
 
 
 def _solve_record_now(coord):
@@ -65820,21 +65826,8 @@ from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF
 from heatpump_optimizer import off_restore as _pa_orr  # noqa: E402
 
 
-def _pa_unload(coord):
-    """The unload as ``async_unload_entry`` runs it: the restore, which writes the baseline
-    row back (ADR-004), the arbiter's release (``async_shutdown``), which writes nothing,
-    then the restore once more behind the released latch."""
-    coord.entry.runtime_data = coord
-    _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
-    _pa_aio.run(_pa.release(coord))
-    _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
 
 
-def _pa_enter_off(coord):
-    """The coordinator's own path into Off: the hook's restore, then the mode."""
-    coord.entry.runtime_data = coord
-    _pa_aio.run(_pa_orr.async_mode_change(coord.hass, coord.entry, coord._config, coord._mode, _PA_OFF))
-    coord._mode = _PA_OFF
 
 
 # #2351: the misdeclared-indoor bound is strict. An indoor entity whose minimum
@@ -66790,160 +66783,26 @@ from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _R11a
 from heatpump_optimizer.inputs import InputReader as _r11ar_Reader  # noqa: E402
 from heatpump_optimizer.optimizer import OptimizationResult as _r11ar_Result  # noqa: E402
 
-_R11AR_IDS = _r11ar_it.count()
-_R11AR_TUYA = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]
 #: The Modbus select: no single heating duty, so a space-only step gates the tank set-point.
 _R11AR_MODBUS = ["Off", "Cool + DHW", "Heat + DHW"]
-#: What each entity reads before the optimizer's first write.
-_R11AR_BASE = {
-    "select.pump_mode": "Heating + DHW", "number.dhw_set": "50", "number.water_set": "45",
-    "switch.hp": "on", "number.freq": "70", "number.valve": "22", "switch.vvc": "on",
-    "number.offset": "0", "switch.dis": "off",
-    "mqtt:ecl110/displace/set": "0", "mqtt:ecl110/command": "0",
-}
-#: The four entities the cycle's own seams write (supply, frequency, valve, hot-water circulation pump).
-_R11AR_FOUR = ("switch.hp", "number.freq", "number.valve", "switch.vvc")
 
 
-def _r11ar_config(duty="control", windows="08:00-09:00", frost=False):
-    return {
-        **_r11ar_golden.coordinator_scenarios()["coord_all_features"],
-        "dhw_setpoint": 50.0, "pump_duty_mode": duty,
-        "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
-        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
-        "heat_pump_switch_entity": "switch.hp",
-        "compressor_freq_entity": "number.freq", "freq_control_mode": "control",
-        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
-        "vvc_pump_entity": "switch.vvc", "heat_curve_displace_entity": "number.offset",
-        "ecl110_displace_set_topic": "ecl110/displace/set", "ecl110_command_topic": "ecl110/command",
-        "dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control",
-        "dhw_windows": windows,  # the null arm's window covers the clock: the circulation pump stays on
-        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
-        # The harness reads no outdoor sensor, so the frost hold (on by default) would hold every idle
-        # step's supply on; these checks are about what an Off or an unload hands back, not the hold.
-        "frost_hold": frost,
-    }
 
 
-def _r11ar_states(base=_R11AR_BASE, options=_R11AR_TUYA):
-    return {
-        "select.pump_mode": FakeState(base["select.pump_mode"], attributes={"options": list(options)}),
-        "number.dhw_set": FakeState(base["number.dhw_set"], attributes={"min": 40, "max": 63}),
-        "number.water_set": FakeState(base["number.water_set"], attributes={"min": 25, "max": 63}),
-        "switch.hp": FakeState(base["switch.hp"]),
-        "number.freq": FakeState(base["number.freq"], attributes={"min": 20, "max": 90}),
-        "number.valve": FakeState(base["number.valve"], attributes={"min": 15, "max": 30}),
-        "switch.vvc": FakeState(base["switch.vvc"]),
-        "number.offset": FakeState(base["number.offset"], unit="K", attributes={"min": -10, "max": 10, "step": 1}),
-        "switch.dis": FakeState(base["switch.dis"]),
-        "mqtt:ecl110/displace/set": FakeState(base["mqtt:ecl110/displace/set"]),
-        "mqtt:ecl110/command": FakeState(base["mqtt:ecl110/command"]),
-        "sensor.indoor": FakeState("21.0", unit="°C"),
-        "sensor.outdoor": FakeState("-5.0", unit="°C"),
-    }
-
 
-def _r11ar_key(data):
-    """The written thing a call names: its entity, or ``mqtt:<topic>`` for a publish."""
-    data = data or {}
-    return data.get("entity_id") or (f"mqtt:{data['topic']}" if "topic" in data else None)
 
 
-def _r11ar_hass(base=_R11AR_BASE, options=_R11AR_TUYA):
-    """A FakeHass whose disinfection switch follows a write at once (the module reads every write back)."""
-    hass = FakeHass(_r11ar_states(base, options))
-    real = hass.services.async_call
-
-    async def device(domain, service, data=None, **kw):
-        out = await real(domain, service, data, **kw)
-        if (data or {}).get("entity_id") == "switch.dis" and service in ("turn_on", "turn_off"):
-            hass.states.get("switch.dis").state = "on" if service == "turn_on" else "off"
-        return out
-    hass.services.async_call = device
-    return hass
 
 
-def _r11ar_settle(hass):
-    """Apply every recorded call to the state machine, as the device would; return them."""
-    calls = list(hass.services.calls)
-    for _domain, service, data in calls:
-        data = data or {}
-        ent = _r11ar_key(data)
-        if service == "publish" and ent is not None:
-            payload = str(data["payload"])
-            if payload.startswith("{"):
-                payload = str(_r11ar_json.loads(payload)["command"]["displace"])
-            hass.states.get(ent).state = payload
-            continue
-        st = hass.states.get(ent) if isinstance(ent, str) else None
-        if st is None:
-            continue
-        if service == "select_option":
-            st.state = str(data["option"])
-        elif service in ("set_value", "set_temperature"):
-            v = data.get("value", data.get("temperature"))
-            st.state = str(int(v) if float(v).is_integer() else v)
-        elif service in ("turn_on", "turn_off"):
-            st.state = "on" if service == "turn_on" else "off"
-    hass.services.calls.clear()
-    return calls
 
 
-def _r11ar_n(calls, entity):
-    """The writes ``entity`` received among ``calls``."""
-    return sum(1 for _d, _s, data in calls if _r11ar_key(data) == entity)
 
 
-async def _r11ar_cycle(c, minute, post=False):
-    """The cycle's write half at T0+minute: the arbiter and supply (and the MQTT and heat-curve arms the
-    action publishes), frequency, valve, circulation pump; ``post`` adds the disinfection follower."""
-    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
-    c._last_optimization = _R11AR_T0 + timedelta(minutes=minute)  # a fresh plan
-    await c._apply_action()
-    await c.async_publish_current_action(reason="scheduled_update")  # the step tail's publish (it left _apply_action)
-    await c._command_frequency()
-    await c._command_valve_target()
-    await c._async_drive_pumps()
-    if post:
-        c._legionella.disinfect.observe(_r11ar_Reader(c.hass, dict(c.entry.data)))
-        await c._legionella.async_track_cycle(None)
 
 
-def _r11ar_coord(hass, entry):
-    c = _R11arCoord(hass, entry)
-    entry.runtime_data = c
-    c._freq_map.recommend = lambda *_a, **_k: 45.0  # input: a frequency map with evidence
-    c._freq_last_write = None  # input: no write inside the rate limit (construction stamps the wall clock)
-    return c
 
 
-async def _r11ar_drive(c, null=False, duties="dd--dd--", disinfect=False, idle=True):
-    """Write phase: a hot-water-only step, then an idle step, of the harness's plan.
 
-    Null arm: the plan starts two hours ahead, so the arbiter serves its baseline row. The action keeps the
-    supply on and the valve at its reading, the frequency map answers the reading, and the circulation pump's
-    window covers the clock. Every write equals the baseline, so nothing can be owed back."""
-    c._mode = _R11AR_AUTO
-    c._optimization_result = _r11ar_plan(duties, start=_R11AR_T0 + timedelta(hours=2) if null else _R11AR_T0)
-    c._current_action = {"heat_pump_on": True, "displace_value": 0.0 if null else 2.0,
-                         "valve_target": 22.0 if null else 20.0}
-    if null:
-        c._freq_map.recommend = lambda *_a, **_k: 70.0
-    written = set()
-    await _r11ar_cycle(c, 1)
-    if disinfect and not null:
-        # A planned disinfection run starts the pump's program (the integration holds the switch on); the
-        # arbiter's next pass raises the tank to the cycle temperature (pump_arbiter._dhw_target).
-        await c._legionella.disinfect.turn_on(dhw_blocked=False)
-    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
-    if not idle:
-        return written - {None}
-    if not null:
-        c._current_action = {"heat_pump_on": False, "displace_value": 3.0, "valve_target": 18.0}
-    await _r11ar_cycle(c, 31)
-    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
-    written.discard(None)
-    return written
 
 
 def _r11ar_window(start_h, end_h):
@@ -66973,16 +66832,8 @@ def _r11ar_read(hass, entities):
     return {e: hass.states.get(e).state for e in entities}
 
 
-def _r11ar_try(fn, *args):
-    """``fn(*args)``, or the exception it raised: a check on a missing symbol fails by name, not by crash."""
-    try:
-        return fn(*args)
-    except Exception as err:  # noqa: BLE001
-        return err
 
 
-def _r11ar_ok(res, pred):
-    return not isinstance(res, BaseException) and bool(pred(res))
 
 
 # ---- B1/B2 (D16-s3-02): the four entities the cycle's seams write ----
@@ -100452,14 +100303,6 @@ _HSR_STEPS = np.arange(96)
 _HSR_PRICES = 1.3 + 0.9 * np.sin(2 * np.pi * (_HSR_STEPS - 30) / 96.0)
 
 
-def _hsr_opt(cost, clamp, p_min, loss=0.4):
-    params = _HsrTP()
-    params.mixing_valve_mode = "none"
-    params.buffer_tank_volume = 750.0
-    params.min_electrical_power, params.max_electrical_power = p_min, 5.5
-    params.dhw_enabled, params.house_heat_loss_scale = False, loss
-    return _hsr_om.HeatPumpOptimizer(
-        _HsrTM(params), _hsr_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost))
 
 
 def _hsr_solve(cost, clamp, p_min, *, running=False, loss=0.4, out_mean=8.0, room=20.5, raises=False):
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index 801aca2855..5a961bfad4 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 106609,
+ "lines": 106452,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",
diff --git a/tests/features_plan.py b/tests/features_plan.py
index d92821e24f..5a0fda79ea 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -1153,29 +1153,11 @@ from types import SimpleNamespace  # noqa: E402
 import numpy as np  # noqa: E402
 from profiles import solve_inputs  # noqa: E402
 
-from heatpump_optimizer.dhw_planner import DhwPlanner, _DhwPlanContext  # noqa: E402
+from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402
 from heatpump_optimizer.optimizer import HeatPumpOptimizer as _StoreOpt, OptimizationConfig as _StoreCfg  # noqa: E402
 from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
 
-# Seam-local copies of the two helpers this span reads from tests/features.py,
-# whose text a seam script may not import: _dhw_ctx and _hsr_opt, each as
-# written there. _ct_params and _CT_PRICES
-# come from tests/plants.py.
-
-
-def _dhw_ctx(*, prices, outdoor, n, dt, c_dhw, p_dhw_max, params,
-             min_run_power=0.1, max_lead_steps=24, humidity=None,
-             import_prices=None, tank_exo_kw=None):
-    """The DHW planners' shared record for direct calls (#1776). The floor
-    repair ranks at ``import_prices``, defaulting to the same series. The
-    store is ``params``' own (its UA and limits) at capacity ``c_dhw``."""
-    return _DhwPlanContext(
-        prices=prices, import_prices=prices if import_prices is None
-        else import_prices,
-        outdoor_temps=outdoor, humidity=humidity,
-        n_steps=n, dt=dt, store=_hdr_with(params.dhw_store, capacity_kwh_per_c=c_dhw),
-        p_dhw_max=p_dhw_max, min_run_power=min_run_power,
-        max_lead_steps=max_lead_steps, tank_exo_kw=tank_exo_kw)
+from plants import _dhw_ctx, _hsr_opt  # noqa: E402
 
 
 # The issue's MFS 600 S (_ct_params) and the flux exchange's prices,
@@ -1187,16 +1169,6 @@ _CT_PRICES[:20] = 0.8
 _CT_PRICES[64:80] = 4.0
 
 
-def _hsr_opt(cost, clamp, p_min, loss=0.4):
-    params = ThermalParameters()
-    params.mixing_valve_mode = "none"
-    params.buffer_tank_volume = 750.0
-    params.min_electrical_power, params.max_electrical_power = p_min, 5.5
-    params.dhw_enabled, params.house_heat_loss_scale = False, loss
-    return _hdr_om.HeatPumpOptimizer(
-        ThermalModel(params), _hdr_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost))
-
-
 _HDR_N = 32
 
 
diff --git a/tests/plants.py b/tests/plants.py
index 364a2854cf..7a6bebf2d8 100644
--- a/tests/plants.py
+++ b/tests/plants.py
@@ -1,6 +1,6 @@
 """Shared fixture plants of tests/features.py and the seam scripts (R11-ARBITER-PLANT).
 
-Every statement below moved here byte-identical from tests/features.py, in its order there.
+Every statement below moved here byte-identical from tests/features.py; each extraction appends its statements in their order there.
 Nothing here runs a check, reads `R`, or patches a production module at import.
 """
 from __future__ import annotations
@@ -44,6 +44,22 @@ import asyncio as _fb_aio  # noqa: E402
 import random as _fb_random  # noqa: E402
 from heatpump_optimizer import pump_arbiter as _fb_pa  # noqa: E402
 from heatpump_optimizer import draw_range as _mr_dr  # noqa: E402
+from heatpump_optimizer.dhw_planner import DhwPlanner, _DhwPlanContext
+from dataclasses import replace as _dhw_store_with  # noqa: E402
+from heatpump_optimizer import off_restore as _pa_orr  # noqa: E402
+import itertools as _r11ar_it  # noqa: E402
+import json as _r11ar_json  # noqa: E402
+import golden as _r11ar_golden  # noqa: E402
+from heatpump_optimizer.const import MODE_AUTO as _R11AR_AUTO, MODE_OFF as _R11AR_OFF  # noqa: E402
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _R11arCoord  # noqa: E402
+from heatpump_optimizer.inputs import InputReader as _r11ar_Reader  # noqa: E402
+import heatpump_optimizer.optimizer as _hsr_om  # noqa: E402
+from heatpump_optimizer.thermal_model import (  # noqa: E402
+    MIN_RUNNING_DRAW_KW as _HSR_RUNS_AT,
+    ThermalModel as _HsrTM,
+    ThermalParameters as _HsrTP,
+    ThermalState as _HsrTS,
+)
 
 
 _R9F13_NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
@@ -614,3 +630,217 @@ class _MrParams:
 
 
 _mr_now = _MR_T0 + timedelta(hours=1)
+
+
+def _dhw_ctx(*, prices, outdoor, n, dt, c_dhw, p_dhw_max, params,
+             min_run_power=0.1, max_lead_steps=24, humidity=None,
+             import_prices=None, tank_exo_kw=None):
+    """The DHW planners' shared record for direct calls (#1776). The floor
+    repair ranks at ``import_prices``, defaulting to the same series. The
+    store is ``params``' own (its UA and limits) at capacity ``c_dhw``."""
+    return _DhwPlanContext(
+        prices=prices, import_prices=prices if import_prices is None
+        else import_prices,
+        outdoor_temps=outdoor, humidity=humidity,
+        n_steps=n, dt=dt, store=_dhw_store_with(params.dhw_store, capacity_kwh_per_c=c_dhw),
+        p_dhw_max=p_dhw_max, min_run_power=min_run_power,
+        max_lead_steps=max_lead_steps, tank_exo_kw=tank_exo_kw)
+
+
+def _pa_unload(coord):
+    """The unload as ``async_unload_entry`` runs it: the restore, which writes the baseline
+    row back (ADR-004), the arbiter's release (``async_shutdown``), which writes nothing,
+    then the restore once more behind the released latch."""
+    coord.entry.runtime_data = coord
+    _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
+    _pa_aio.run(_pa.release(coord))
+    _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
+
+
+def _pa_enter_off(coord):
+    """The coordinator's own path into Off: the hook's restore, then the mode."""
+    coord.entry.runtime_data = coord
+    _pa_aio.run(_pa_orr.async_mode_change(coord.hass, coord.entry, coord._config, coord._mode, _PA_OFF))
+    coord._mode = _PA_OFF
+
+
+_R11AR_IDS = _r11ar_it.count()
+
+
+_R11AR_TUYA = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]
+
+
+#: What each entity reads before the optimizer's first write.
+_R11AR_BASE = {
+    "select.pump_mode": "Heating + DHW", "number.dhw_set": "50", "number.water_set": "45",
+    "switch.hp": "on", "number.freq": "70", "number.valve": "22", "switch.vvc": "on",
+    "number.offset": "0", "switch.dis": "off",
+    "mqtt:ecl110/displace/set": "0", "mqtt:ecl110/command": "0",
+}
+
+
+#: The four entities the cycle's own seams write (supply, frequency, valve, hot-water circulation pump).
+_R11AR_FOUR = ("switch.hp", "number.freq", "number.valve", "switch.vvc")
+
+
+def _r11ar_config(duty="control", windows="08:00-09:00", frost=False):
+    return {
+        **_r11ar_golden.coordinator_scenarios()["coord_all_features"],
+        "dhw_setpoint": 50.0, "pump_duty_mode": duty,
+        "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
+        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
+        "heat_pump_switch_entity": "switch.hp",
+        "compressor_freq_entity": "number.freq", "freq_control_mode": "control",
+        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
+        "vvc_pump_entity": "switch.vvc", "heat_curve_displace_entity": "number.offset",
+        "ecl110_displace_set_topic": "ecl110/displace/set", "ecl110_command_topic": "ecl110/command",
+        "dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control",
+        "dhw_windows": windows,  # the null arm's window covers the clock: the circulation pump stays on
+        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
+        # The harness reads no outdoor sensor, so the frost hold (on by default) would hold every idle
+        # step's supply on; these checks are about what an Off or an unload hands back, not the hold.
+        "frost_hold": frost,
+    }
+
+
+def _r11ar_states(base=_R11AR_BASE, options=_R11AR_TUYA):
+    return {
+        "select.pump_mode": FakeState(base["select.pump_mode"], attributes={"options": list(options)}),
+        "number.dhw_set": FakeState(base["number.dhw_set"], attributes={"min": 40, "max": 63}),
+        "number.water_set": FakeState(base["number.water_set"], attributes={"min": 25, "max": 63}),
+        "switch.hp": FakeState(base["switch.hp"]),
+        "number.freq": FakeState(base["number.freq"], attributes={"min": 20, "max": 90}),
+        "number.valve": FakeState(base["number.valve"], attributes={"min": 15, "max": 30}),
+        "switch.vvc": FakeState(base["switch.vvc"]),
+        "number.offset": FakeState(base["number.offset"], unit="K", attributes={"min": -10, "max": 10, "step": 1}),
+        "switch.dis": FakeState(base["switch.dis"]),
+        "mqtt:ecl110/displace/set": FakeState(base["mqtt:ecl110/displace/set"]),
+        "mqtt:ecl110/command": FakeState(base["mqtt:ecl110/command"]),
+        "sensor.indoor": FakeState("21.0", unit="°C"),
+        "sensor.outdoor": FakeState("-5.0", unit="°C"),
+    }
+
+
+def _r11ar_key(data):
+    """The written thing a call names: its entity, or ``mqtt:<topic>`` for a publish."""
+    data = data or {}
+    return data.get("entity_id") or (f"mqtt:{data['topic']}" if "topic" in data else None)
+
+
+def _r11ar_hass(base=_R11AR_BASE, options=_R11AR_TUYA):
+    """A FakeHass whose disinfection switch follows a write at once (the module reads every write back)."""
+    hass = FakeHass(_r11ar_states(base, options))
+    real = hass.services.async_call
+
+    async def device(domain, service, data=None, **kw):
+        out = await real(domain, service, data, **kw)
+        if (data or {}).get("entity_id") == "switch.dis" and service in ("turn_on", "turn_off"):
+            hass.states.get("switch.dis").state = "on" if service == "turn_on" else "off"
+        return out
+    hass.services.async_call = device
+    return hass
+
+
+def _r11ar_settle(hass):
+    """Apply every recorded call to the state machine, as the device would; return them."""
+    calls = list(hass.services.calls)
+    for _domain, service, data in calls:
+        data = data or {}
+        ent = _r11ar_key(data)
+        if service == "publish" and ent is not None:
+            payload = str(data["payload"])
+            if payload.startswith("{"):
+                payload = str(_r11ar_json.loads(payload)["command"]["displace"])
+            hass.states.get(ent).state = payload
+            continue
+        st = hass.states.get(ent) if isinstance(ent, str) else None
+        if st is None:
+            continue
+        if service == "select_option":
+            st.state = str(data["option"])
+        elif service in ("set_value", "set_temperature"):
+            v = data.get("value", data.get("temperature"))
+            st.state = str(int(v) if float(v).is_integer() else v)
+        elif service in ("turn_on", "turn_off"):
+            st.state = "on" if service == "turn_on" else "off"
+    hass.services.calls.clear()
+    return calls
+
+
+def _r11ar_n(calls, entity):
+    """The writes ``entity`` received among ``calls``."""
+    return sum(1 for _d, _s, data in calls if _r11ar_key(data) == entity)
+
+
+async def _r11ar_cycle(c, minute, post=False):
+    """The cycle's write half at T0+minute: the arbiter and supply (and the MQTT and heat-curve arms the
+    action publishes), frequency, valve, circulation pump; ``post`` adds the disinfection follower."""
+    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
+    c._last_optimization = _R11AR_T0 + timedelta(minutes=minute)  # a fresh plan
+    await c._apply_action()
+    await c.async_publish_current_action(reason="scheduled_update")  # the step tail's publish (it left _apply_action)
+    await c._command_frequency()
+    await c._command_valve_target()
+    await c._async_drive_pumps()
+    if post:
+        c._legionella.disinfect.observe(_r11ar_Reader(c.hass, dict(c.entry.data)))
+        await c._legionella.async_track_cycle(None)
+
+
+def _r11ar_coord(hass, entry):
+    c = _R11arCoord(hass, entry)
+    entry.runtime_data = c
+    c._freq_map.recommend = lambda *_a, **_k: 45.0  # input: a frequency map with evidence
+    c._freq_last_write = None  # input: no write inside the rate limit (construction stamps the wall clock)
+    return c
+
+
+async def _r11ar_drive(c, null=False, duties="dd--dd--", disinfect=False, idle=True):
+    """Write phase: a hot-water-only step, then an idle step, of the harness's plan.
+
+    Null arm: the plan starts two hours ahead, so the arbiter serves its baseline row. The action keeps the
+    supply on and the valve at its reading, the frequency map answers the reading, and the circulation pump's
+    window covers the clock. Every write equals the baseline, so nothing can be owed back."""
+    c._mode = _R11AR_AUTO
+    c._optimization_result = _r11ar_plan(duties, start=_R11AR_T0 + timedelta(hours=2) if null else _R11AR_T0)
+    c._current_action = {"heat_pump_on": True, "displace_value": 0.0 if null else 2.0,
+                         "valve_target": 22.0 if null else 20.0}
+    if null:
+        c._freq_map.recommend = lambda *_a, **_k: 70.0
+    written = set()
+    await _r11ar_cycle(c, 1)
+    if disinfect and not null:
+        # A planned disinfection run starts the pump's program (the integration holds the switch on); the
+        # arbiter's next pass raises the tank to the cycle temperature (pump_arbiter._dhw_target).
+        await c._legionella.disinfect.turn_on(dhw_blocked=False)
+    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
+    if not idle:
+        return written - {None}
+    if not null:
+        c._current_action = {"heat_pump_on": False, "displace_value": 3.0, "valve_target": 18.0}
+    await _r11ar_cycle(c, 31)
+    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
+    written.discard(None)
+    return written
+
+
+def _r11ar_try(fn, *args):
+    """``fn(*args)``, or the exception it raised: a check on a missing symbol fails by name, not by crash."""
+    try:
+        return fn(*args)
+    except Exception as err:  # noqa: BLE001
+        return err
+
+
+def _r11ar_ok(res, pred):
+    return not isinstance(res, BaseException) and bool(pred(res))
+
+
+def _hsr_opt(cost, clamp, p_min, loss=0.4):
+    params = _HsrTP()
+    params.mixing_valve_mode = "none"
+    params.buffer_tank_volume = 750.0
+    params.min_electrical_power, params.max_electrical_power = p_min, 5.5
+    params.dhw_enabled, params.house_heat_loss_scale = False, loss
+    return _hsr_om.HeatPumpOptimizer(
+        _HsrTM(params), _hsr_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost))

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
