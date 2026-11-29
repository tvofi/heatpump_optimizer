"""The extraction itself, as a spike: write tests/plants.py and the edited tests/features.py.

Reads plant_closure.py's --json output (statements by first and last line, names,
rebound names) for the tree at REPO, and writes into OUT (a copy of REPO's tests/):
  plants.py    a docstring, then every import line of tests/features.py that binds a
               name the moved statements read (R2: features.py keeps its own), then the
               moved statements, byte-identical and in base order, each with the comment
               block directly above it;
  features.py  the same file less those statements; one `from plants import (...)` line
               before `R = Results("Feature modules")`, of every moved name not rebound;
               and, R4, `from plants import NAME  # noqa: E402` at the old site of a name
               another statement of features.py also binds.
No other line of features.py changes. This is the shape the fixer re-derives at the
stage's own merge base; it never merges.

usage: PYTHONPATH=tests/hastub python3 extract.py REPO EXTRACTION.json OUT_TESTS_DIR
"""
import ast
import json
import sys
from pathlib import Path

repo, ext_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ext = json.loads(ext_path.read_text())
src = (repo / "tests/features.py").read_text()
lines = src.splitlines(keepends=True)
tree = ast.parse(src)
names = set(ext["names"])
rebound = set(ext["rebound"])
spans = sorted(tuple(x) for x in ext["stmts"])
by_first = {min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])]): n for n in tree.body}


def comment_above(first):
    """The 1-based first line of the comment block directly above line `first` (no blank gap)."""
    i = first
    while i >= 2 and lines[i - 2].lstrip().startswith("#"):
        i -= 1
    return i


moved_ranges = []
for a, b in spans:
    moved_ranges.append((comment_above(a), b, a))
moved_lines = set()
for c, b, _ in moved_ranges:
    moved_lines |= set(range(c, b + 1))

# Free reads of the moved statements, and the import lines that bind them.
reads = set()
for a, _ in spans:
    st = by_first[a]
    reads |= {n.id for n in ast.walk(st) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
reads -= names
imports, seen = [], set()
cut = src[: src.index('R = Results("Feature modules")')].count("\n") + 1
last_moved = max(b for _, b in spans)
for n in tree.body:
    if n.lineno > last_moved:
        break
    if isinstance(n, (ast.Import, ast.ImportFrom)):
        bound = {(a.asname or a.name).split(".")[0] for a in n.names}
    elif (isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
          and ast.unparse(n.value.func) in ("importlib.import_module", "__import__")):
        bound = {t.id for t in n.targets if isinstance(t, ast.Name)}
    else:
        continue
    if bound & reads:
        text = "".join(lines[n.lineno - 1:n.end_lineno])
        if text not in seen:
            seen.add(text)
            imports.append(text)
# A name the header binds by a non-import statement (rare): reported, the fixer imports it.
header_bound = set()
for n in tree.body:
    if n.lineno >= cut:
        break
    if isinstance(n, ast.Assign):
        header_bound |= {t.id for t in n.targets if isinstance(t, ast.Name)}
unresolved = sorted(reads & header_bound)

doc = ('"""Shared fixture plants of tests/features.py and the seam scripts (R11-ARBITER-PLANT).\n\n'
       "Every statement below moved here byte-identical from tests/features.py, in its order there.\n"
       "Nothing here runs a check, reads `R`, or patches a production module at import.\n"
       '"""\n')
body = [doc, "from __future__ import annotations\n\n", *imports]
for c, b, _ in moved_ranges:
    body.append("\n\n" + "".join(lines[c - 1:b]).strip("\n") + "\n")
(out / "plants.py").write_text("".join(body))

header_names = sorted(names - rebound)
imp = "from plants import (  # noqa: E402 -- R11-ARBITER-PLANT: the shared fixture plants\n" + "".join(
    f"    {n},\n" for n in header_names) + ")\n"
r4_at = {}
for c, b, a in moved_ranges:
    st = by_first[a]
    b_names = ({st.name} if hasattr(st, "name") else
               {x.id for t in getattr(st, "targets", [getattr(st, "target", None)]) if t is not None
                for x in ast.walk(t) if isinstance(x, ast.Name)})
    rb = sorted(b_names & rebound)
    if rb:
        r4_at[c] = "from plants import " + ", ".join(rb) + "  # noqa: E402\n"
new = []
for i, line in enumerate(lines, 1):
    if i == cut:
        new.append(imp)
    if i in r4_at:
        new.append(r4_at[i])
    if i in moved_lines:
        continue
    new.append(line)
(out / "features.py").write_text("".join(new))
print(f"plants.py: {len(imports)} import line(s), {len(moved_ranges)} statement(s), "
      f"{sum(b - c + 1 for c, b, _ in moved_ranges)} line(s) with their comments")
print(f"features.py: {len(lines)} -> {''.join(new).count(chr(10))} lines; header import of "
      f"{len(header_names)} name(s); R4 re-imports {len(r4_at)}: {sorted(r4_at.values())}")
if unresolved:
    print(f"header names bound by a non-import statement that a moved statement reads: {unresolved}")

# A seam script's same-text copy of a moved statement (dup_scan.py finds them) becomes one
# `from plants import` line at the first copy's place; nothing else in the script changes.
moved_dump = {}
for a, _ in spans:
    st = by_first[a]
    moved_dump[ast.dump(st)] = st
for f in sorted((repo / "tests").glob("features_*.py")):
    s_text = f.read_text()
    s_lines = s_text.splitlines(keepends=True)
    drop, got = set(), []
    for n in ast.parse(s_text).body:
        if ast.dump(n) in moved_dump:
            nm = (n.name if hasattr(n, "name") else
                  next(t.id for t in n.targets if isinstance(t, ast.Name)))
            got.append((n.lineno, nm))
            drop |= set(range(n.lineno, n.end_lineno + 1))
    if not got:
        continue
    first = min(x for x, _ in got)
    line = "from plants import " + ", ".join(nm for _, nm in sorted(got)) + "  # noqa: E402\n"
    # the first copy's own text is replaced by the import line
    res = []
    for i, ln in enumerate(s_lines, 1):
        if i == first:
            res.append(line)
        if i in drop:
            continue
        res.append(ln)
    (out / f.name).write_text("".join(res))
    print(f"{f.name}: {len(got)} same-text cop(ies) replaced by `{line.strip()}`")
