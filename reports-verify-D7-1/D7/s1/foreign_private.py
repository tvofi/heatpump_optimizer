#!/usr/bin/env python3
"""Metric: attribute sites that name another module's class's private method on a receiver that is not self/cls/super().

A site is ``x._m`` where ``_m`` is a private method or property defined in a class of some other module and in no class of
this one, and that no code also stores as an attribute (whose it is would be a guess). Keyed on the member's name, so a rename of the receiver changes nothing.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/foreign_private.py
Instrumented: tests/structure.py:private_reach_sites, the ratchet's one encapsulation row (coordinator only).
Perturbation: one ``planner._dhw_shortfall`` read more in whatif.py, in memory: this count +1, the ratchet's row stays.
Baseline 9b111749; Linux x86_64. Expected: exact.
"""
import ast
import collections
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
S = lib.S
FN = (ast.FunctionDef, ast.AsyncFunctionDef)


def census(tr):
    home = collections.defaultdict(set)
    for p, t in tr:
        for c in ast.walk(t):
            if isinstance(c, ast.ClassDef):
                for f in c.body:
                    if isinstance(f, FN) and f.name.startswith("_") and not f.name.startswith("__"):
                        home[f.name].add((p.stem, c.name))
    for _p, t in tr:                 # a name some object also stores (``self._data = ``) does not say whose it is: left out
        for n in ast.walk(t):
            if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store):
                home.pop(n.attr, None)
    out = collections.defaultdict(list)
    for p, t in tr:
        for n in ast.walk(t):
            if isinstance(n, ast.Attribute) and n.attr in home and p.stem not in {m for m, _c in home[n.attr]}:
                r = ast.unparse(n.value)
                if r not in ("self", "cls") and not r.startswith("super("):
                    out[(p.stem, tuple(sorted(home[n.attr])))].append((n.attr, n.lineno, r[:24]))
    return out


def row(tr):
    pkg = S.Package(tr)
    return S.reach_weight(S.private_reach_sites(S.CoordinatorRoles(pkg, S.ReceiverTypes(pkg))))


tr = lib.trees()
got = census(tr)
for (m, owner), v in sorted(got.items()):
    print(f"  {m}.py -> {owner}: {len(v)} {sorted({a for a, _l, _r in v})} lines {[l for _a, l, _r in v]}")
lib.result("foreign_private_sites", sum(map(len, got.values())))
lib.result("reaching_modules", len({m for m, _o in got}))
lib.result("private_reach_ratchet", row(tr))
for p, t in tr:
    if p.stem == "whatif":
        t.body += ast.parse("def _zz(planner):\n    return planner._dhw_shortfall\n").body
lib.result("foreign_private_sites_one_more", sum(map(len, census(tr).values())))
lib.result("private_reach_ratchet_one_more", row(tr))
lib.tail()
