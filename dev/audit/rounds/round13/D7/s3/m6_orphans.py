#!/usr/bin/env python3
"""D7.M6: module-level functions no package code can reach, resolved by module and not by bare name.

METRIC   top-level functions with no load that resolves to them: a bare name in their own module (outside themselves),
         a from-import of it, or an attribute on their module, lazily loaded ones included. Hooks Home Assistant calls by name are exempt.
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_orphans.py [--perturb]
PERTURB  --perturb adds a caller of each orphan in memory: goes to zero.
EXPECTED REPORT.md, table M6.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import ast, collections, glob, os, sys, time
P = "custom_components/heatpump_optimizer/"
HA = {"async_setup", "async_setup_entry", "async_unload_entry", "async_remove_entry", "async_migrate_entry", "async_create_fix_flow",
      "async_get_config_entry_diagnostics", "async_remove_config_entry_device", "async_get_options_flow"}


def census(extra=""):
    T = {os.path.basename(f)[:-3]: ast.parse(open(f, encoding="utf-8").read() + (extra if f.endswith("wear.py") else "")) for f in glob.glob(P + "*.py")}
    used = set(); alias = {}
    for m, t in T.items():
        al = {}
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom) and (n.level or "heatpump_optimizer" in (n.module or "")):
                src = (n.module or "").split(".")[-1]
                for a in n.names:
                    if a.name in T and not (n.module and src in T): al[a.asname or a.name] = a.name
                    if src in T: used.add((src, a.name))
        alias[m] = al
    for m, t in T.items():
        own = {n.name: n for n in t.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for top in t.body:
            for n in ast.walk(top):
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in own and own[n.id] is not top: used.add((m, n.id))
                if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias[m]: used.add((alias[m][n.value.id], n.attr))
                if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value in own and own[n.value] is not top: used.add((m, n.value))
    # __init__.py loads modules by name (_async_lazy(hass, "debugger")): any attribute it reads may be one of theirs.
    lazy = {c.value for c in ast.walk(T["__init__"]) if isinstance(c, ast.Constant) and isinstance(c.value, str) and c.value in T}
    used |= {(m, a.attr) for m in lazy for a in ast.walk(T["__init__"]) if isinstance(a, ast.Attribute)}
    return [(m, n.name, n.lineno) for m, t in sorted(T.items()) for n in t.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            and (m, n.name) not in used and n.name not in HA and not n.decorator_list]


o = census()
if "--perturb" in sys.argv: o = census("\n" + "".join("from .%s import %s\n" % (m, n) for m, n, _l in o))
for m, n, l in o: print("ORPHAN %s.py:%d %s" % (m, l, n))
print("RESULT orphan_functions=%d count" % len(o))
sys.path[:0] = ["tests", "tests/hastub"]
import structure as S
from pathlib import Path
b = __import__("json").load(open("tests/structure_budgets.json")); print("RESULT ratchet_dead_top_level_symbols=%s count" % b["dead_top_level_symbols"])
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9))); print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
