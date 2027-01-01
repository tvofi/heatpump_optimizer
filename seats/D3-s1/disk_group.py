#!/usr/bin/env python3
"""D3-s1 round 13: whole, unmodified check scripts on mutants written to disk, several mutants per run.

METRIC  survives = mutants with which the script exits as it does unmutated, alone or in a green group;
        killed = single mutants with which it gains failing checks (tests/mutation_table.py `killed`).
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/disk_group.py INV.json OUT_DIR --scripts tests/a.py ... --ids FILE [--jobs N] [--group 12]
        OUT_DIR gets one SCRIPT.jsonl per script; a second start skips what it holds.
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux, 4 cores
HOOKS   the mutated lines of custom_components/heatpump_optimizer/*.py in a throw-away worktree.
PERTURB the mutants. Null: each script runs unmutated first. Control: ids the script is known to kill read killed.

A group holds mutants of different functions. A green run clears all of them (rows carry g); a red one is
halved down to the single mutant; with --no-split it is recorded with every failing check and its section
(`fails`) and whether the script ran to its end, and settle_red.py drives the members there one by one.
--trust-green skips the unmutated run where the out file already holds a green one. One mutant can hide another: a candidate reported as a finding is re-run alone.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, ast, collections, contextlib, json, subprocess, sys, tempfile, threading, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.abspath("tests")]
with contextlib.redirect_stdout(sys.stderr):
    import mutation_table as mt
from fork_drive import Mutator
BASE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
ap = argparse.ArgumentParser(); ap.add_argument("inv"); ap.add_argument("out"); ap.add_argument("--scripts", nargs="+"); ap.add_argument("--ids")
ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--group", type=int, default=12); ap.add_argument("--timeout", type=int, default=14000)
ap.add_argument("--no-split", action="store_true"); ap.add_argument("--trust-green", action="store_true")
a = ap.parse_args(); inv = json.load(open(a.inv)); mu = Mutator(); os.makedirs(a.out, exist_ok=True)
ids = [int(x) for x in open(a.ids).read().split()]; tmp = tempfile.mkdtemp(prefix="d3s1-dg-"); lock = threading.Lock(); base, todo, busy = {}, collections.deque(), [0]


def where(i):
    s = inv[i]; n = next((n for x, y, n in mu.file(s["file"])[1] if x <= s["line"] <= y), None)
    if isinstance(n, ast.ClassDef): n = next((m for m in n.body if m.lineno <= s["line"] <= m.end_lineno), n)
    return s["file"], getattr(n, "lineno", 0)


def rec(sc, **k):
    with lock, open(f"{a.out}/{os.path.basename(sc)[:-3]}.jsonl", "a") as f: f.write(json.dumps(dict(u=sc, **k)) + "\n")


def run(sc, wt): return mt.run_script(sc, wt, a.timeout, ["--all", BASE] if sc.endswith("env_drift.py") else None)


def work(k):
    wt = f"{tmp}/wt{k}"
    with lock: subprocess.run(["git", "worktree", "add", "--detach", "-q", wt, "HEAD"], check=True)
    try:
        while True:
            with lock:
                t = next((t for t in todo if t[1] is None or t[0] in base), None)
                if t is None and not todo and not busy[0]: return
                if t: todo.remove(t); busy[0] += 1
            if not t: time.sleep(1); continue
            sc, g = t
            if g is None:
                r = run(sc, wt); rec(sc, i=None, v="baseline", rc=r.rc, n=mt.failing_count(r), s=round(r.seconds, 1)); base[sc] = r
            else:
                src = {}
                for i in g:
                    s = inv[i]; p = f"{wt}/{s['file']}"; src.setdefault(p, open(p).read()); ls = open(p).read().split("\n"); assert ls[s["line"] - 1] == s["old"]
                    ls[s["line"] - 1] = s["new"]; open(p, "w").write("\n".join(ls))
                try: r = run(sc, wt)
                finally: [open(p, "w").write(t) for p, t in src.items()]
                t = r.stdout + r.stderr; red = mt.killed(sc, r, base[sc]) or r.rc == mt.TIMEOUT_RC
                by = next((x.strip()[:200] for x in t.splitlines() if x.lstrip().startswith("FAIL")), t[-200:]) if red else None
                sec, fails = None, []
                for x in t.splitlines() if red else ():
                    if x.startswith("-- "): sec = x[3:].strip()
                    elif x.lstrip().startswith("FAIL"): fails.append([sec, x.strip()[5:165]])
                if red and len(g) > 1 and a.no_split and r.seconds > 120: rec(sc, i=None, v="red", g=g, by=by, s=round(r.seconds, 1), fails=fails, last=t.strip()[-200:])
                elif red and len(g) > 1:
                    h = len(g) // 2; rec(sc, i=None, v="red", g=g, by=by, s=round(r.seconds, 1))
                    with lock: todo.extendleft([(sc, g[h:]), (sc, g[:h])])
                else:
                    for i in g: rec(sc, i=i, v=("timeout" if r.rc == mt.TIMEOUT_RC else "killed") if red else "survives", rc=r.rc, by=by, s=round(r.seconds, 1), **({"g": g} if len(g) > 1 else {}))
            with lock: busy[0] -= 1
    finally:
        with lock: subprocess.run(["git", "worktree", "remove", "--force", wt], capture_output=True)


for sc in a.scripts:
    f = f"{a.out}/{os.path.basename(sc)[:-3]}.jsonl"; q = [json.loads(l) for l in open(f)] if os.path.exists(f) else []; did = {r["i"] for r in q}; red = [r["g"] for r in q if r["v"] == "red" and "fails" in r]; gs = []
    if a.trust_green and any(r["v"] == "baseline" and r["rc"] == 0 for r in q): base[sc] = mt.ScriptRun(0, 0, 0.0, "", "")
    for i in ids:
        if i in did or any(i in g for g in red): continue
        g = next((g for g in gs if len(g) < a.group and where(i) not in {where(x) for x in g}), None)
        g.append(i) if g else gs.append([i])
    if gs and sc not in base: todo.append((sc, None))
    if gs: todo.extend((sc, g) for g in gs)
ts = [threading.Thread(target=work, args=(k,)) for k in range(a.jobs)]; [t.start() for t in ts]; [t.join() for t in ts]
for sc in a.scripts:
    q = [json.loads(l) for l in open(f"{a.out}/{os.path.basename(sc)[:-3]}.jsonl")]
    print(f"RESULT {os.path.basename(sc)[:-3]}: survives={len({r['i'] for r in q if r['v'] == 'survives'})} killed={len({r['i'] for r in q if r['v'] == 'killed'})} mutants")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
