#!/usr/bin/env python3
"""Metric: name_kept_members rows that sit on a typing.Protocol's own declarations, and what one more declaration adds.

Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/protocol_rows.py
Instrumented: tests/structure.py:live_census (the row's own counter), on the package's trees changed in memory.
Perturbation: (a) declare one existing name more on the Protocol _Horizon: +1; (b) make the Protocol classes'
annotations name their implementer instead (drop the ``Protocol`` declarations' bodies): the row falls by the share.
Baseline 9b111749; Linux x86_64. Expected: exact.
"""
import ast
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
S = lib.S


def protocols(tr):
    return {c.name: c for _p, t in tr for c in ast.walk(t) if isinstance(c, ast.ClassDef)
            and any(ast.unparse(b).split("[")[0].endswith("Protocol") for b in c.bases)}


def kept(change=None):
    tr = lib.trees()
    if change:
        change(protocols(tr))
    pkg = S.Package(tr)
    _ds, dead, names, _dc, _dn = S.live_census(tr, pkg, S.ReceiverTypes(pkg), ha_loaded=S.ha_loaded_modules(tr))
    return len(dead), names


def declare(ps):
    # ``params`` is already a field elsewhere in the package and loaded there; declaring it says nothing new is untyped
    ps["_Horizon"].body += ast.parse("@property\ndef params(self) -> object: ...").body


def strip(ps):
    for c in ps.values():
        c.body = [s for s in c.body if not isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))] or [ast.Pass()]


names = set(protocols(lib.trees()))
print("  Protocol classes in the package:", sorted(names))
arms = {"base": None, "declare": declare, "strip": strip}
arm = sys.argv[1] if len(sys.argv) > 1 else None
for a in [arm] if arm else arms:
    dead, rows = kept(arms[a])
    on = [r for r in rows if r[1] in names]
    lib.result(f"name_kept_{a}", len(rows))
    lib.result(f"name_kept_on_protocol_declarations_{a}", len(on))
    lib.result(f"dead_methods_{a}", dead)
lib.tail()
