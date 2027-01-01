#!/usr/bin/env python3
"""D11-s5 M4: print each SURVIVED row of mutants.tsv with its function, guard and refusal text.

Metric: surviving refusal sites per instrument, less those in the self-test's own exit path (tag self-exit).
Run: python3 dev/audit/rounds/round13/D11/s5/survivors.py dev/audit/rounds/round13/D11/s5/mutants.tsv [basename ...]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Reads rows refusal_mutants.py measured; measures nothing itself.
"""
import ast, collections, re, sys
rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
only, tally = sys.argv[2:], collections.Counter()
for f in sorted({r[0] for r in rows}):
    if only and f.split("/")[-1] not in only:
        continue
    src = open(f).read(); L = src.splitlines()
    fn, guard = {}, {}
    if f.endswith(".py"):
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for i in range(n.lineno, n.end_lineno + 1):
                    if i not in fn or fn[i][1] < n.lineno: fn[i] = (n.name, n.lineno)
            if isinstance(n, (ast.If, ast.ExceptHandler)):
                for i in range(n.lineno, n.body[-1].end_lineno + 1):
                    if guard.get(i, 0) < n.lineno: guard[i] = n.lineno
    todo = sorted({(int(r[1].split(":")[0]), r[1].split(":")[1]) for r in rows if r[0] == f and r[2] == "SURVIVED"})
    show = []
    for i, k in todo:
        g = guard.get(i, i)
        text = (L[g - 1].strip() + " => " if g != i else "") + " ".join(x.strip() for x in L[i - 1:i + (2 if k != "guard" else 1)])
        tag = "self-exit" if re.search(r"self.?test|\bfailed\b", text) and k in ("status", "return", "guard") else ""
        tally[f, bool(tag)] += 1
        if not tag: show.append(f"  {i} {k} [{fn.get(i, ('-',))[0]}] {text[:230]}")
    n = sum(r[0] == f and r[1] != "CONTROL" for r in rows)
    if show: print(f"## {f.split('/')[-1]} survivors={len(show)} of {n}"); print("\n".join(show))
print(f"RESULT survivors={sum(v for (f, t), v in tally.items() if not t)} sites")
print(f"RESULT survivors_self_exit={sum(v for (f, t), v in tally.items() if t)} sites")
