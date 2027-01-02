"""Mutation-ledger rows whose quoted line is no longer in their function (stale), and deleted rows whose line still is (a pin lost).

cwd: a tree with history. usage: stale_pins.py <base sha>
"""
import ast
import json
import subprocess
import sys
from pathlib import Path

BASE = sys.argv[1]


def funcs(path):
    text, out = Path(path).read_text(), {}
    lines = text.splitlines()

    def walk(node, prefix):
        for n in ast.iter_child_nodes(node):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                out[prefix + n.name] = lines[n.lineno - 1:n.end_lineno]
                walk(n, prefix + n.name + ".")
            else:
                walk(n, prefix)
    walk(ast.parse(text), "")
    return out


CACHE = {}


def stands(row):
    """True: the line is still in the function; False: the function is there, the line is not; None: no such function."""
    path, _, qual = row["anchor"].split(" ")[0].partition(":")
    if not Path(path).exists():
        return None
    if path not in CACHE:
        CACHE[path] = funcs(path)
    body = CACHE[path].get(qual)
    if body is None:
        return None
    return any(row["old"].strip() in line for line in body) or row["old"].strip() in "\n".join(body)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


rows = [(p, json.loads(p.read_text())) for p in Path("tests/mutation_ledger").rglob("*.json")]
stale = [(p, r) for p, r in rows if "old" in r and stands(r) is not True]
for p, r in stale:
    print("STALE", p.parent.name, p.name, stands(r), r["old"].strip()[:110])
gone = [g for g in git("diff", "--name-only", "--diff-filter=D", BASE, "HEAD", "--", "tests/mutation_ledger").split("\n") if g]
lost = 0
for name in gone:
    row = json.loads(git("show", f"{BASE}:{name}"))
    if stands(row):
        lost += 1
        print("LOST ", "/".join(name.split("/")[-2:]), "|", row["old"].strip()[:150])
print(f"rows {len(rows)}, stale {len(stale)}, deleted {len(gone)}, of them with the line still in its function {lost}")
