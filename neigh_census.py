"""The census of hand-written number reads over other branches: what each adds, and what it does to removed names.

    python3 neigh_census.py REPO BASE HEAD REF ...   (PYTHONPATH: the head tree's tests/hastub and tests)
"""
import ast
import re
import subprocess
import sys

import finite_boundary as fb

repo, base, head, refs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
PKG = "custom_components/heatpump_optimizer"


def git(*args, ok=True):
    run = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return run.stdout if run.returncode == 0 or ok else None


def names(text):
    """Module-level names a file defines or imports."""
    out = set()
    for st in ast.parse(text).body:
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(st.name)
        elif isinstance(st, (ast.Import, ast.ImportFrom)):
            out |= {(a.asname or a.name).split(".")[0] for a in st.names}
        elif isinstance(st, ast.Assign):
            out |= {t.id for t in st.targets if isinstance(t, ast.Name)}
        elif isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name):
            out.add(st.target.id)
    return out


gone = {}
for path in git("diff", "--name-only", f"{base}..{head}", "--", f"{PKG}/*.py").split():
    lost = names(git("show", f"{base}:{path}")) - names(git("show", f"{head}:{path}"))
    if lost:
        gone[path] = lost
print("names this change takes away, by file:", {p.rsplit("/", 1)[1]: sorted(n) for p, n in gone.items()})
for ref in refs:
    tip = git("rev-parse", ref).strip()
    fork = git("merge-base", base, tip).strip()
    changed = [p for p in git("diff", "--name-only", f"{fork}..{tip}", "--", f"{PKG}/*.py").split()]
    grown, uses = {}, []
    for path in changed:
        one = path.rsplit("/", 1)[1]
        now = git("show", f"{tip}:{path}", ok=False)
        if now is None:
            continue
        was = git("show", f"{fork}:{path}", ok=False) or ""
        a, b = fb._hand_reads({one: was}), fb._hand_reads({one: now})
        grown |= {s: (a.get(s, 0), n) for s, n in b.items() if n > a.get(s, 0)}
        added = [l[1:] for l in git("diff", "-U0", f"{fork}..{tip}", "--", path).split("\n") if l.startswith("+") and not l.startswith("+++")]
        for name in gone.get(path, ()):
            hits = [l.strip()[:110] for l in added if re.search(rf"\b{re.escape(name)}\b", l)]
            uses += [f"{one} adds a use of {name}: {h}" for h in hits]
    open_ = {s: v for s, v in grown.items() if not s.startswith(fb._LEAVING)}
    if open_ or uses:
        print(f"{ref.rsplit('/', 1)[1]} {tip[:10]}")
        for s, v in sorted(open_.items()):
            print("    new hand-written read", s, f"{v[0]} -> {v[1]}", "(listed site)" if s in fb._HAND_READ_DISPOSITIONS else "")
        for u in uses:
            print("    ", u)
print("looked at", len(refs), "branches")
