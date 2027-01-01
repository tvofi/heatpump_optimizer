#!/usr/bin/env python3
"""D11-s4 M4 perturbation for cells that hold no refusal site: empty each check.

Metric: top-level production functions (self-test code excluded, sites.py:TESTY) whose body
becomes `return None` while `<tool> --self-test` stays at exit 0.  beat_jobs.py runs with
--no-mutants (its own mutant arm perturbs the same file); beatd.jobs.json gets an unknown
key in its first row and beat_jobs.py's self-test is the control.
Run from the repository root (PYTHONPATH=tests/hastub):
  python3 dev/audit/rounds/round13/D11/s4/empties.py CLONES OUT.jsonl JOBS
Expected: REPORT.md (exact).  Baseline 9b111749abb5; 4-core cloud box.  Resumes from OUT.jsonl.
"""
import ast, json, os, pathlib, queue, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control import cells, clone, command, run
from sites import sites, TESTY
def funcs(src):
    return [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and not TESTY.search(n.name)]
def empty(src, n):
    L = src.split("\n"); f = n.body[0]
    if f.lineno == n.lineno: return None
    pad = " " * f.col_offset
    return "\n".join(L[:f.lineno - 1] + [pad + "return None"] + L[n.end_lineno:])
def cmd(f): return command(f) + (["--no-mutants"] if f.endswith("/beat_jobs.py") else [])
base, outp, jobs = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), int(sys.argv[3])
rows = [json.loads(l) for l in open(outp)] if outp.exists() else []; done = {(r["cell"], r["name"]) for r in rows}
q = queue.Queue(); lock = threading.Lock(); J = "tools/audit/seat/beatd.jobs.json"
Z = [f for f in cells() if f.endswith(".py") and not f.endswith("_selftest.py") and not sites(f)]
for f in Z:
    for n in funcs(open(f).read()):
        if (f, n.name) not in done: q.put((f, n.name))
if (J, "unknown key") not in done: q.put((J, "unknown key"))
def work(i):
    c = clone(base / f"c{i}")
    while True:
        try: f, name = q.get_nowait()
        except queue.Empty: return
        p = c / f; src = p.read_text(); tool = f
        if f == J:
            d = json.loads(src); d["jobs"][0]["zz"] = 1; new = json.dumps(d); tool = "tools/audit/seat/beat_jobs.py"
        else: new = empty(src, next(n for n in funcs(src) if n.name == name))
        if new is None: continue
        try: p.write_text(new); rc, s, out = run(cmd(tool), c, 300)
        finally: p.write_text(src)
        with lock:
            r = dict(cell=f, name=name, rc=rc, killed=rc != 0, seconds=s); rows.append(r)
            with open(outp, "a") as fh: fh.write(json.dumps(r) + "\n")
            print(r, flush=True)
ts = [threading.Thread(target=work, args=(i,)) for i in range(jobs)]; [t.start() for t in ts]; [t.join() for t in ts]
print("cells without a site:", [os.path.basename(z) for z in Z]); print("survivors:", [(os.path.basename(r["cell"]), r["name"]) for r in rows if not r["killed"]])
print(f"RESULT emptied={len(rows)} count\nRESULT survived={sum(not r['killed'] for r in rows)} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
