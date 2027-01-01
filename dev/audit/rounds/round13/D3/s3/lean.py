#!/usr/bin/env python3
"""Lean whole run: the mutant is live from the first import, the script runs front to back, and only statements
that took over THR seconds and never execute the site's line are skipped, with every statement that reads a name
they bind; one the site's run needs keeps its producers. A control with over MAXMARKS broken statements refuses.
Metric: KILLED when the run fails a check (or raises in a statement) that the unmutated run with the same skips does not.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/lean.py <script> <cover.json> <mutants.json> <out.jsonl> <jobs> [thr]
Hooks the import of the mutated production module. Null control: the unmutated run per distinct skip set. Baseline 9b111749."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forkmut as fm
import json, signal, tempfile, time, traceback
script, cover, muts, out = sys.argv[1], *map(os.path.abspath, sys.argv[2:5]); jobs = int(sys.argv[5]); thr = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
C = json.load(open(cover)); M = json.load(open(muts)); P = len(fm.PKG)
import ast
BODY = fm.units(script); READ, BIND, LAST, HEAD = [], [], [], []
for st in BODY:
    names = [x for x in ast.walk(st) if isinstance(x, ast.Name)]
    b = {x.id for x in names if not isinstance(x.ctx, ast.Load)} | {getattr(st, "name", None)}
    for x in ast.walk(st):  # an in-place write binds its root too
        if isinstance(x, (ast.Attribute, ast.Subscript)) and isinstance(x.ctx, ast.Store):
            while isinstance(x, (ast.Attribute, ast.Subscript)): x = x.value
            if isinstance(x, ast.Name): b.add(x.id)
    READ.append({x.id for x in names if isinstance(x.ctx, ast.Load)} - {"R"}); BIND.append(b)
    HEAD.append(isinstance(st, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.If, ast.Try, ast.With)))
cur = {}
for i in range(len(BODY)):
    LAST.append({x: cur[x] for x in READ[i] if x in cur})
    for x in BIND[i]: cur[x] = i
def skips(m):
    if m["fn"]: us = set(C["cover"].get(m["file"][P:], {}).get(str(m["probe"]), []))
    else: us = {u for f, l in fm.readers(fm.const_name(m)) for u in C["cover"].get(f, {}).get(l, [])} if m["kind"] == "CONST" else set()
    n = len(C["secs"]); drop = {i for i, s in enumerate(C["secs"]) if s > thr and i not in us and not HEAD[i]}
    while True:  # a dropped producer drops its readers; a reader that must run keeps its producers
        need, out = set(), set(drop)
        for i in range(n):
            if i in us or HEAD[i]: continue
            if any(LAST[i].get(x) in out for x in READ[i]): out.add(i)
        for i in range(n):
            if i not in out:
                need |= {LAST[i][x] for x in READ[i] if LAST[i].get(x) in drop}
        if not need: return frozenset(out)
        drop -= need
def child(m, skip, log):
    os.setsid(); fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_TRUNC); os.dup2(fd, 1); os.dup2(fd, 2)
    sys.stdout = sys.stderr = open(1, "w", buffering=1, closefd=False); sys.argv = [script]
    if m:
        import importlib.machinery as im
        full, plain = os.path.join(fm.ROOT, m["file"]), im.SourceFileLoader.get_code
        L = open(full).read().splitlines(); assert L[m["line"] - 1] == m["old"]; L[m["line"] - 1] = m["new"]
        im.SourceFileLoader.get_code = lambda self, name: compile("\n".join(L) + "\n", full, "exec", dont_inherit=True) if os.path.realpath(self.path) == full else plain(self, name)
    path, body, flags, ns = fm.setup(script)
    for i, s in enumerate(body):
        if i in skip: continue
        a = fm.fails(ns)
        try: fm.step(s, path, flags, ns)
        except SystemExit: break
        except BaseException as e: print(f"\n@@ raise line {s.lineno} {type(e).__name__}")
        if fm.fails(ns) > a: print(f"\n@@ fail line {s.lineno}")
    os._exit(0)
seen = {json.loads(l)["id"] for l in open(out)} if os.path.exists(out) else set()
todo = [(m, skips(m)) for m in M if m["id"] not in seen]
work = [(None, s) for s in {s for _, s in todo}] + todo
tmp = tempfile.mkdtemp(prefix="lean-"); live, k, null, held = {}, 0, {}, []
MAXMARKS = 5
LIM = 300 + 5 * sum(s for s in C["secs"] if s <= thr)
def verdict(m, skip, marks, fo):
    if len(null[skip] - {"timeout"}) > MAXMARKS: print(f"REFUSED {m['id']} control marks={len(null[skip])}", flush=True); return
    new = sorted(marks - null[skip]); v = "HANG" if "timeout" in marks else "KILLED" if new else "SURVIVED"
    print(json.dumps({"id": m["id"], "v": v, "script": script, "line": new[0].split()[3] if new and v == "KILLED" else "", "lean": thr, "new": len(new)}), file=fo, flush=True)
with open(out, "a") as fo:
    while k < len(work) or live:
        while k < len(work) and len(live) < jobs:
            log = f"{tmp}/{k}"; pid = os.fork()
            if pid == 0: child(*work[k], log)
            live[pid] = (k, log, time.time()); k += 1
        pid, _ = os.waitpid(-1, os.WNOHANG); marks = None
        for p, (kk, log, t) in list(live.items()):
            if p == pid: marks = {x for x in open(log, errors="replace").read().splitlines() if x.startswith("@@")}
            elif time.time() - t > LIM: os.killpg(p, signal.SIGKILL); os.waitpid(p, 0); marks = {"timeout"}
            else: continue
            live.pop(p); m, skip = work[kk]
            if m is None:
                null[skip] = marks; print(f"NULL skips={len(skip)} marks={len(marks)} {time.time() - t:.0f}s", flush=True)
                for h in [h for h in held if h[1] == skip]: verdict(*h, fo); held.remove(h)
            elif skip in null: verdict(m, skip, marks, fo)
            else: held.append((m, skip, marks))
        time.sleep(0.2)
print("LEAN DONE", script, flush=True); os._exit(0)
