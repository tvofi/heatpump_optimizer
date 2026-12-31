#!/usr/bin/env python3
"""D11-s5 M4: sort the measured refusal sites into the two seams the findings name, and count what survived.

Metric A (exit seam): sites that ARE a process exit status -- `return <n>`/`return 1 if ..` or sys.exit in a
  function named main/run/sync or called as `raise SystemExit(f())` / `sys.exit(f())` -- surviving their control.
Metric B (read seam): `raise` sites whose guard is a failed read (tests returncode/rc/code, or an except clause), surviving.
Rows: every *.tsv refusal_mutants.py wrote beside this file; a site a second control (cross.tsv) kills is not a survivor.
Run: python3 dev/audit/rounds/round13/D11/s5/classes.py [-v]      Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import ast, collections, glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); res, files = {}, set()
for t in ("mutants.tsv", "mutants_pr.tsv", "mutants_np.tsv", "cross.tsv"):
    if not os.path.exists(f"{HERE}/{t}"): continue
    for l in open(f"{HERE}/{t}"):
        r = l.rstrip("\n").split("\t"); files.add(r[0])
        if r[1] == "CONTROL": continue
        k = (r[0], int(r[1].split(":")[0]), r[1].split(":")[1])
        if t != "cross.tsv" or r[2] == "killed": res[k] = r[2]
# killed by a control no map above runs whole: tests/entities.py's recarry fixture (entities_slice.py measures it)
res[("tools/audit/seat/review_carry.py", 348, "status")] = "killed"
A, B, other = [collections.defaultdict(lambda: [[], 0]) for _ in range(3)]
READ = re.compile(r"\breturncode\b|\brc\b|\bcode\b|\bstatus\b|\bprc\b")
info = {}
for f in {k[0] for k in res if k[0].endswith(".py")}:
    tree = ast.parse(open(f).read()); fn, guard = {}, {}
    exits = {c.func.id for n in ast.walk(tree) if isinstance(n, (ast.Raise, ast.Call))
             for c in ([n.exc.args[0]] if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and n.exc.args else n.args if isinstance(n, ast.Call) and ast.unparse(n.func).endswith("exit") else [])
             if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)} | {"main", "run", "sync"}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for i in range(n.lineno, n.end_lineno + 1):
                if i not in fn or fn[i][1] < n.lineno: fn[i] = (n.name, n.lineno)
        if isinstance(n, (ast.If, ast.ExceptHandler)):
            for i in range(n.lineno, n.body[-1].end_lineno + 1):
                if i not in guard or guard[i][0] < n.lineno:
                    guard[i] = (n.lineno, "except" if isinstance(n, ast.ExceptHandler) else ast.unparse(n.test))
    info[f] = fn, guard, exits
for (f, line, kind), v in res.items():
    b = os.path.basename(f)
    if b.endswith("selftest.py") or not f.endswith(".py"): tgt = other
    else:
        fn, guard, exits = info[f]; name = fn.get(line, ("",))[0]; g = guard.get(line, (0, ""))[1]
        tgt = A if kind in ("return", "status", "exit") and name in exits else B if kind == "raise" and (g == "except" or READ.search(g)) else other
    tgt[b][1] += 1
    if v == "SURVIVED": tgt[b][0].append(line)
for name, d in (("exit", A), ("read", B), ("other", other)):
    s, n = sum(len(x[0]) for x in d.values()), sum(x[1] for x in d.values())
    if "-v" in sys.argv:
        for b in sorted(d): print(f"  {name}\t{b}\t{len(d[b][0])} of {d[b][1]}\t{','.join(map(str, sorted(d[b][0])))}")
    print(f"RESULT {name}_sites={n} sites"); print(f"RESULT {name}_survivors={s} sites")
    loo = [s - len(x[0]) for x in d.values()]
    print(f"RESULT {name}_instruments_with_survivor={sum(bool(x[0]) for x in d.values())} of {len(d)}"); print(f"RESULT {name}_survivors_worst_instrument_dropped={min(loo or [0])} sites")
