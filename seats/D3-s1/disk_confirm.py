#!/usr/bin/env python3
"""D3-s1 round 13: the on-disk confirmation of a pre-screened survivor.

METRIC  survives = mutants, written into the production file of a throw-away worktree, on which the
        unmodified check script exits as it does unmutated (tests/mutation_table.py `failing_count`).
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/disk_confirm.py INV.json OUT.jsonl --scripts tests/a.py ... --ids 1,2 [--jobs N]
        (env_drift.py is run as CI does: --all 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894)
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux, 4 cores
HOOKS   the mutated line of custom_components/heatpump_optimizer/<file>.py, named per row of OUT.jsonl.
PERTURB each id is one production edit; with --control the ids 1477 is replaced by a mutant the script
        is known to kill, and the survivor count moves. Null: the unmutated tree is run first per script.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, contextlib, json, queue, subprocess, sys, tempfile, threading, time
sys.path[:0] = ["tests"]
with contextlib.redirect_stdout(sys.stderr):
    import mutation_table as mt
BASE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
ap = argparse.ArgumentParser(); ap.add_argument("inv"); ap.add_argument("out"); ap.add_argument("--scripts", nargs="+"); ap.add_argument("--ids"); ap.add_argument("--jobs", type=int, default=2)
ap.add_argument("--timeout", type=int, default=7000)
a = ap.parse_args(); inv = json.load(open(a.inv)); ids = [int(x) for x in a.ids.split(",")]
tmp = tempfile.mkdtemp(prefix="d3s1-disk-"); out = open(a.out, "a", buffering=1); q = queue.Queue(); base, lock = {}, threading.Lock()


def run(sc, wt):
    return mt.run_script(sc, wt, a.timeout, ["--all", BASE] if sc.endswith("env_drift.py") else None)


def meas(r):
    """typing_ruler.py's measured counts: its census is red on a host without the pinned stubs, so a
    mutant is read there by a count that grew past the baseline's."""
    import re
    return {k: int(n) for k, n in re.findall(r"FAIL (\S+) did not grow  \[recorded \d+, measured (\d+)", r.stdout)}


def work(k):
    wt = f"{tmp}/wt{k}"
    with lock: subprocess.run(["git", "worktree", "add", "--detach", "-q", wt, "HEAD"], check=True)
    try:
        while True:
            try: sc, i = q.get_nowait()
            except queue.Empty: return
            if i is None:
                r = run(sc, wt); base[sc] = r
                out.write(json.dumps(dict(i=None, u=sc, v="baseline", rc=r.rc, meas=meas(r), n=mt.failing_count(r), s=round(r.seconds, 1))) + "\n"); q.task_done(); continue
            while sc not in base: time.sleep(1)
            s = inv[i]; p = mt.Path(wt) / s["file"]; ls = p.read_text().split("\n"); assert ls[s["line"] - 1] == s["old"]; ls[s["line"] - 1] = s["new"]
            with mt.source_swapped(p, "\n".join(ls)): r = run(sc, wt)
            t = r.stdout + r.stderr
            by = next((x.strip()[:200] for x in t.splitlines() if x.lstrip().startswith("FAIL")), t[-200:]) if r.rc else None
            out.write(json.dumps(dict(i=i, u=sc, v="timeout" if r.rc == mt.TIMEOUT_RC else "killed" if mt.killed(sc, r, base[sc]) else "survives", rc=r.rc, meas=meas(r), n=mt.failing_count(r), s=round(r.seconds, 1), by=by, file=s["file"], line=s["line"], new=s["new"].strip())) + "\n")
    finally:
        with lock: subprocess.run(["git", "worktree", "remove", "--force", wt], capture_output=True)


for sc in a.scripts: q.put((sc, None))
for i in ids:
    for sc in a.scripts: q.put((sc, i))
ts = [threading.Thread(target=work, args=(k,)) for k in range(a.jobs)]
[t.start() for t in ts]; [t.join() for t in ts]
rows = [json.loads(l) for l in open(a.out)]
for sc in a.scripts:
    print(f"RESULT survives_{os.path.basename(sc)[:-3]}={len({r['i'] for r in rows if r['u'] == sc and r['v'] == 'survives'})} of {len(ids)} mutants")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
