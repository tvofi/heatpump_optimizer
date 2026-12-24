#!/usr/bin/env python3
"""touch.py PULLS.json OUT.jsonl: per merged pull request, the production functions its diff touched, on the side BEFORE it.

Side before = the merge commit's first parent, so only the pull request's own change is read. A hunk that
only inserts is charged to the function enclosing the insertion point; a function that is new is listed
under `new`. Python functions come from `ast`; a card (.js) hunk is charged to its file, and to the
function by metrics the later stage adds. Runs one process per core.
"""
import ast, json, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
PKG = "custom_components/heatpump_optimizer/"
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, errors="replace")

@lru_cache(4096)
def spans(blob):
    """[(first, last, qualname)] of every function, innermost last; decorators included."""
    r = git("cat-file", "blob", blob)
    try:
        tree = ast.parse(r.stdout)
    except (SyntaxError, ValueError):
        return ()
    out = []
    def walk(node, prefix):
        for c in ast.iter_child_nodes(node):
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = f"{prefix}{c.name}"
                if not isinstance(c, ast.ClassDef):
                    out.append((min([c.lineno, *[d.lineno for d in c.decorator_list]]), c.end_lineno, q))
                walk(c, q + ".")
            else:
                walk(c, prefix)
    walk(tree, "")
    return tuple(out)

def owner(sp, line):
    """The outermost function holding the line: a nested helper belongs to the function it is written in."""
    hit = [s for s in sp if s[0] <= line <= s[1]]
    return min(hit, key=lambda s: s[0])[2] if hit else "<module>"

def one(pr):
    m = pr["merge_commit_sha"]
    base = git("rev-parse", "-q", "--verify", f"{m}^1").stdout.strip()
    row = {"pr": pr["number"], "merge": m, "base": base, "parents": len(git("log", "-1", "--format=%P", m).stdout.split())}
    if not base:
        return row | {"error": "merge commit absent"}
    num = git("diff", "--numstat", "--no-renames", base, m).stdout.split("\n")
    files = [l.split("\t") for l in num if l.count("\t") == 2]
    row["files_total"] = len(files)
    row["prod"] = {f: [int(a), int(d)] for a, d, f in files if f.startswith(PKG) and a != "-"}
    old, new = {}, {}
    code = [f for f in row["prod"] if f.endswith((".py", ".js"))]
    for f in code:
        ob = git("rev-parse", "-q", "--verify", f"{base}:{f}").stdout.strip()
        nb = git("rev-parse", "-q", "--verify", f"{m}:{f}").stdout.strip()
        so, sn = (spans(ob) if ob and f.endswith(".py") else ()), (spans(nb) if nb and f.endswith(".py") else ())
        names = {s[2] for s in so}
        for l in git("diff", "-U0", "--no-renames", base, m, "--", f).stdout.split("\n"):
            h = HUNK.match(l)
            if not h:
                continue
            o, on, n, nn = int(h[1]), int(h[2] or 1), int(h[3]), int(h[4] or 1)
            for x in (range(o, o + on) if on else ()):
                k = owner(so, x) if so or f.endswith(".py") else "<file>"
                old.setdefault(f[len(PKG):], {}).setdefault(k, [0, 0])[1] += 1
            for x in range(n, n + nn):
                k = owner(sn, x) if sn or f.endswith(".py") else "<file>"
                side = old if (k in names or k.startswith("<")) else new
                side.setdefault(f[len(PKG):], {}).setdefault(k, [0, 0])[0] += 1
    return row | {"touched": old, "new": new}

if __name__ == "__main__":
    prs = json.load(open(sys.argv[1]))
    with ProcessPoolExecutor() as ex, open(sys.argv[2], "w") as out:
        for r in ex.map(one, prs, chunksize=8):
            out.write(json.dumps(r, sort_keys=True) + "\n")
