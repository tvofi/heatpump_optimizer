"""Reviewer's driver: the repository's own R10 N-log-flood barrier (tests/entities.py),
its three definitions executed alone, on the merge base and on the head.
Run from the head's worktree: python3 logflood_barrier.py
"""
import ast
import os
import re
import subprocess
from collections import Counter

DEFS = ("_r10_unlatched_logs", "_r10_log_verdict", "_R10_LOG_ALLOWED_BY_REASON", "_R10_LOG_ALLOWED", "_R10_LATCH_WORD")
PKG = "custom_components/heatpump_optimizer/"


def show(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], text=True)


def verdict(ref):
    ns = {"ast": ast, "re": re, "Counter": Counter}
    for node in ast.parse(show(ref, "tests/entities.py")).body:
        name = getattr(node, "name", None)
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
        if name in DEFS:
            exec(compile(ast.Module([node], []), "entities", "exec"), ns)
    paths = subprocess.check_output(["git", "ls-tree", "--name-only", ref, PKG], text=True).split()
    found = ns["_r10_unlatched_logs"]({os.path.basename(p): show(ref, p) for p in paths if p.endswith(".py")})
    return sum(found.values()), ns["_r10_log_verdict"](found)


base = subprocess.check_output(["git", "merge-base", "origin/main", "HEAD"], text=True).strip()
for tag, ref in (("base", base), ("head", "HEAD")):
    total, wrong = verdict(ref)
    print(f"RESULT logflood_barrier {tag} unlatched={total} refused={wrong} {'FAILS' if wrong else 'passes'}")
