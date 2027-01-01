#!/usr/bin/env python3
"""What does the architecture score read for a decomposition of optimizer.py? (docs/architecture.md#b5f0869f6d)

Metric: |delta-S| of tools/audit/archscore/score.py --delta between the baseline package and a copy whose self-contained
optimizer.py functions moved to a new module, private names made public. Instrumented: archscore.vector:measure over
optimizer.py. RUN from a git checkout of the baseline (about a minute):
  python3 dev/audit/rounds/round13/D6/s10/optimizer_move.py OUTDIR [--perturb]
Perturbation --perturb: only functions that name no other package module's names move; the score must return to 0, as the
sentence says every optimizer decomposition does. Expected 1.0 and 0.0, exact. Counts only, no timing.
Machine: linux x86_64 cloud container. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import ast, builtins, json, shutil, subprocess, sys
from pathlib import Path
PKG = "custom_components/heatpump_optimizer"


def move(root, mod):
    p = root / PKG / f"{mod}.py"; src = p.read_text(); tree = ast.parse(src); lines = src.splitlines(keepends=True)
    imp = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    top = {n.name for n in tree.body if hasattr(n, "name")} | {y.id for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign)) for y in ast.walk(n) if isinstance(y, ast.Name) and isinstance(y.ctx, ast.Store)}
    fns = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef) and not n.decorator_list}
    uses = {k: ({y.id for y in ast.walk(n) if isinstance(y, ast.Name)} & top) - {k} for k, n in fns.items()}
    go = set(fns)
    if "--perturb" in sys.argv:  # leave behind every function that names another package module's names
        sib = {(a.asname or a.name) for n in imp if isinstance(n, ast.ImportFrom) and n.level for a in n.names}
        go = {k for k in go if not sib & {y.id for y in ast.walk(fns[k]) if isinstance(y, ast.Name)}}
    while (bad := {k for k in go if uses[k] - go}): go -= bad
    assert go, mod
    spans = sorted((fns[k].lineno - 1, fns[k].end_lineno) for k in go)
    body = ["".join(lines[a:b]) for a, b in spans]
    for a, b in reversed(spans): del lines[a:b]
    names = {y.id for k in go for y in ast.walk(fns[k]) if isinstance(y, ast.Name)}
    head = ["from __future__ import annotations\n"]
    for n in imp:
        if isinstance(n, ast.ImportFrom) and n.module == "__future__": continue
        keep = [a for a in n.names if (a.asname or a.name).split(".")[0] in names]
        if keep:
            n.names = keep; head.append(ast.unparse(n) + "\n")
    (root / PKG / f"{mod}_parts.py").write_text("".join(head) + "\n\n" + "\n\n".join(body))
    last = max(n.end_lineno for n in imp if n.lineno < spans[0][0] + 1)
    lines.insert(last, f"from .{mod}_parts import " + "(" + ", ".join(sorted(go)) + ")\n")
    p.write_text("".join(lines))
    # a mover names what it exports: each moved private gets a public name, so the move itself adds no private crossing
    import re
    texts = {q: q.read_text() for q in (root / PKG).glob("*.py")}
    for k in sorted(go, key=len, reverse=True):
        if k.startswith("_"):
            new = f"{mod}_{k.strip('_')}"
            texts = {q: re.sub(rf"(?<![\w]){re.escape(k)}(?![\w])", new, s) for q, s in texts.items()}
    for q, s in texts.items(): q.write_text(s); ast.parse(s)
    return len(go), sum(b - a for a, b in spans)


out = Path(sys.argv[1]); mod = "optimizer"
head = out / f"tree_{mod}"; shutil.rmtree(head, ignore_errors=True); shutil.copytree(PKG, head / PKG)
n, loc = move(head, mod); print(f"moved {n} functions, {loc} lines out of {mod}.py", flush=True)
js = [out / f"vec_{mod}_{n}.json" for n in ("base", "head")]
ps = [subprocess.Popen([sys.executable, "tools/audit/archscore/vector.py", r], stdout=open(f, "w")) for f, r in zip(js, (".", str(head)))]
assert not any(q.wait() for q in ps)
r = subprocess.run([sys.executable, "tools/audit/archscore/score.py", "--delta", *map(str, js)], text=True, capture_output=True)
print(r.stdout[-3000:], r.stderr[-800:]); print(f"RESULT optimizer_split_abs_dS={abs(json.loads(r.stdout)['dS']):.4f} score"); print("RESULT moved_lines=%d lines" % loc)
