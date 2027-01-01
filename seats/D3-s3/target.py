#!/usr/bin/env python3
"""Run only chosen top-level statements of a script, by line, with every earlier statement they read from.
Metric: `@@ fail|raise` marks per mutant on those statements, in a tree whose file on disk holds the mutant.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/target.py <work dir> <ids.json> <script> <line,line,...> <out.jsonl>
Null control: the unmutated tree first; it must carry no mark, or the run refuses. Baseline 9b111749."""
import ast, json, os, subprocess, sys
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import forkmut as fm
if sys.argv[1] == "--in":
    script, lines = sys.argv[2], {int(x) for x in sys.argv[3].split(",")}
    path, body, flags, ns = fm.setup(script); last, prod = {}, []
    for i, st in enumerate(body):
        nm = [x for x in ast.walk(st) if isinstance(x, ast.Name)]
        prod.append({j for x in nm if isinstance(x.ctx, ast.Load) for j in last.get(x.id, ())})
        b = {x.id for x in nm if not isinstance(x.ctx, ast.Load)}; grow = set()
        if isinstance(st, (ast.Import, ast.ImportFrom)): b |= {(a.asname or a.name).split(".")[0] for a in st.names}
        if hasattr(st, "name"): b.add(st.name)
        for x in ast.walk(st):
            if isinstance(x, (ast.Attribute, ast.Subscript)) and isinstance(x.ctx, ast.Store):
                while isinstance(x, (ast.Attribute, ast.Subscript, ast.Call)): x = x.func if isinstance(x, ast.Call) else x.value
                if isinstance(x, ast.Name) and x.id != "R": grow.add(x.id)
        for x in b: last[x] = {i}
        for x in grow - b: last.setdefault(x, set()).add(i)
    want = {i for i, s in enumerate(body) if s.lineno in lines}; todo = list(want)
    while todo:
        for j in prod[todo.pop()] - want: want.add(j); todo.append(j)
    for i in sorted(want | {i for i, s in enumerate(body) if isinstance(s, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and i < max(want)}):
        a = fm.fails(ns)
        try: fm.step(body[i], path, flags, ns)
        except BaseException as e: print(f"\n@@ raise {body[i].lineno} {type(e).__name__}")
        if fm.fails(ns) > a: print(f"\n@@ fail {body[i].lineno}")
    print("\n@@ END", len(want), flush=True); os._exit(0)
W, ids, script, lines, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4], sys.argv[5]
M = {m["id"]: m for m in json.load(open(f"{W}/mutants.json"))}
t = Path(f"{W}/tgt{os.getpid()}"); git = lambda *a: subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout  # noqa: E731
git("worktree", "add", "--detach", "--quiet", str(t), "HEAD")
for f in git("ls-files", "-z", "--deleted").split("\0"):
    if f: (t / f).unlink(missing_ok=True)
def go():
    r = subprocess.run([sys.executable, os.path.abspath(__file__), "--in", script, lines], cwd=t, capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    return [l[3:] for l in r.stdout.splitlines() if l.startswith("@@")]
base = go(); print("NULL", base[-4:], flush=True)
if len(base) == 1:
    with open(out, "a") as fo:
        for i in ids:
            m = M[i]; p = t / m["file"]; src = p.read_text(); L = src.splitlines(); assert L[m["line"] - 1] == m["old"]; L[m["line"] - 1] = m["new"]
            p.write_text("\n".join(L) + "\n"); g = go(); p.write_text(src)
            bad = [x for x in g if not x.startswith("END")]
            print(json.dumps({"id": i, "v": "KILLED" if bad else "SURVIVED", "script": script, "line": bad[0].split()[1] if bad else "", "target": lines}), file=fo, flush=True); print(i, bad, flush=True)
git("worktree", "remove", "--force", str(t))
