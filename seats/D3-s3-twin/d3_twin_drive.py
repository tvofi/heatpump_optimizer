#!/usr/bin/env python3
"""D3-s3-twin full-run mutant driver (round 13): each mutant written on disk in a
private git-worktree copy of the tree, each driver script run there as the gate
runs it, a kill read by tests/mutation_table.py's own rule.

Metric: per (mutant, script) unit, killed = the script's run on the mutated copy
  names a failing check its unmutated baseline does not (early stop on the first
  such `FAIL <name>` line; otherwise mutation_table.killed() on the whole run).
  A site (`FILE:LINE KIND` of `tools/audit/enumerate.py d3-sites`) is killed when
  every mutant on it is killed by some script.
Instrumented symbols: each mutant's production line (custom_components/...), the
  gate scripts named in tests/closures.json, judged by
  tests/mutation_table.py:killed / failing_count / _CHECK_FAIL.
Perturbation: --null (a comment-only edit per script) must read SURVIVED; a unit
  whose script's null reads killed is void (status null_failed).
Command (repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_twin_drive.py \
    --units UNITS.json --out RESULTS.jsonl [--workers 3] [--shard k/n] [--baseline-sha SHA]
  UNITS.json: [{"anchor": ..., "scripts": [...]}]; scripts tried in order, first kill stops.
Output: one JSON line per unit to --out (flushed), skipped on restart when present;
  RESULT lines at the end. Expected: verify mode over the seed-13 sample, 40 killed.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B15, 4 cores, shared.
All wall numbers are provisional: true.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, fcntl, json, queue, re, signal, subprocess, sys, tempfile
import threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tests"))
import mutation_table as mt  # noqa: E402

NAME = re.compile(r"^\s*FAIL\s+(.+?)(?:  \[.*)?\s*$")
FULL_ONLY = {"tests/entities.py"}  # green run prints negative-control FAILs
BASE = {}
BASE_LOCK = threading.Lock()
DRIFT_LOCK = Path(tempfile.gettempdir()) / "d3_twin_drift.lock"


def load1():
    return float(open("/proc/loadavg").read().split()[0])


def run(script, tree, timeout, ref, baseline_fails=None):
    """ScriptRun plus early-stop flag; baseline_fails: set of FAIL names of the
    unmutated run (None = run whole)."""
    args, env = mt.drive_spec(script, ref)
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "PYTHONUNBUFFERED": "1", **env}
    t0 = time.monotonic()
    lock = None
    if script == "tests/env_drift.py":
        lock = open(DRIFT_LOCK, "w")
        fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        p = subprocess.Popen([sys.executable, script, *args], cwd=tree, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, start_new_session=True)
        err = []
        te = threading.Thread(target=lambda: err.append(p.stderr.read()), daemon=True)
        te.start()
        out, early, first = [], False, None
        deadline = t0 + timeout
        timer = threading.Timer(timeout, lambda: os.killpg(p.pid, signal.SIGKILL))
        timer.start()
        for line in p.stdout:
            out.append(line)
            if baseline_fails is not None and script not in FULL_ONLY:
                m = NAME.match(line)
                if m and m.group(1) not in baseline_fails:
                    early, first = True, m.group(1)
                    os.killpg(p.pid, signal.SIGKILL)
                    break
        p.wait()
        timer.cancel()
        te.join(5)
        secs = time.monotonic() - t0
        if not early and time.monotonic() >= deadline:
            return mt.ScriptRun(mt.TIMEOUT_RC, 0, secs, "".join(out), "timeout", True), False, None
        r = mt.ScriptRun(p.returncode, 0, secs, "".join(out), "".join(err))
        return r._replace(failed=mt.failing_count(r)), early, first
    finally:
        if lock:
            fcntl.flock(lock, fcntl.LOCK_UN)
            lock.close()


def fails_of(r):
    return {m.group(1) for m in map(NAME.match, r.stdout.splitlines()) if m}


def baseline(script, tree, ref, secs):
    with BASE_LOCK:
        if script in BASE:
            return BASE[script]
        BASE[script] = None
    to = mt.driver_timeout(600, secs.get(script, 300) * 2)
    r, _, _ = run(script, tree, to, ref)
    BASE[script] = r
    return r


def get_base(script, tree, ref, secs):
    b = baseline(script, tree, ref, secs)
    while b is None:
        time.sleep(5)
        b = BASE.get(script)
    return b


def clone(dest):
    """mutation_table.clone_tree, but the seat tree deletes ~7000 tracked files
    (the export's removed registers): a worktree of HEAD with the same files
    deleted and the working tree overlaid."""
    subprocess.run(["git", "worktree", "add", "--detach", "--quiet", str(dest), "HEAD"],
                   cwd=ROOT, check=True, capture_output=True)
    gone = subprocess.run(["git", "ls-files", "-z", "--deleted"], cwd=ROOT, check=True,
                          capture_output=True).stdout.split(b"\0")
    for g in filter(None, gone):
        (dest / g.decode()).unlink(missing_ok=True)
    listing = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             cwd=ROOT, check=True, capture_output=True).stdout.split(b"\0")
    keep = b"\0".join(f for f in listing if f and (ROOT / f.decode()).is_file())
    tar = subprocess.run(["tar", "-c", "--null", "-T", "-", "-f", "-"], cwd=ROOT, check=True,
                         input=keep, stdout=subprocess.PIPE).stdout
    subprocess.run(["tar", "-x", "-C", str(dest)], input=tar, check=True)
    return dest


def mutants_of(anchor, inv):
    return [m for m in inv if m["anchor"] == anchor]


def drive_unit(u, tree, inv, ref, secs, null):
    muts = mutants_of(u["anchor"], inv)
    row = {"anchor": u["anchor"], "mutants": len(muts), "tried": [], "load1": load1()}
    if not muts:
        row["status"] = "no_mutant"
        return row
    per = []
    for m in muts:
        verdict = None
        for s in u["scripts"]:
            b = get_base(s, tree, ref, secs)
            if b.timed_out:
                row["tried"].append({"script": s, "skip": "baseline_timeout"})
                continue
            if null.get(s) == "killed":
                row["tried"].append({"script": s, "skip": "null_failed"})
                continue
            path = tree / m["file"]
            lines = path.read_text().splitlines(True)
            lines[m["line"] - 1] = m["new"] + "\n"
            to = mt.driver_timeout(300, max(b.seconds, secs.get(s, 0)))
            with mt.source_swapped(path, "".join(lines)):
                r, early, first = run(s, tree, to, ref, fails_of(b))
            k = early or mt.killed(s, r, b)
            row["tried"].append({"script": s, "line": m["line"], "new": m["new"].strip()[:120],
                                 "rc": r.rc, "failed": r.failed, "early": early,
                                 "first_fail": first or (mt.failed_checks(r)[:1] or [None])[0] if k else None,
                                 "timed_out": r.timed_out, "secs": round(r.seconds, 1),
                                 "killed": k})
            if k:
                verdict = s
                break
        per.append(verdict)
    row["status"] = "killed" if all(per) else "survived"
    row["killers"] = per
    return row


def null_controls(scripts, tree, ref, secs, files):
    out = {}
    for s in scripts:
        nm = mt.null_control(mt.ROOT / files[s])
        b = get_base(s, tree, ref, secs)
        if nm is None:
            out[s] = "no_null"
            continue
        with mt.null_edit(tree, nm):
            r, early, _ = run(s, tree, mt.driver_timeout(300, b.seconds), ref, fails_of(b))
        out[s] = "killed" if (early or mt.killed(s, r, b)) else "survived"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--units", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--shard", default="1/1")
    ap.add_argument("--baseline-sha", default="9b111749abb52c7e075c7b6c1f5afe1ebb2d0894")
    ap.add_argument("--trees", default=None)
    a = ap.parse_args()
    k, n = map(int, a.shard.split("/"))
    units = json.load(open(a.units))
    units = [u for i, u in enumerate(units) if i % n == k - 1]
    done = set()
    if os.path.exists(a.out):
        for l in open(a.out):
            try:
                done.add(json.loads(l)["anchor"])
            except (ValueError, KeyError):
                pass
    todo = [u for u in units if u["anchor"] not in done]
    inv = mt.inventory()
    secs = mt.recorded_seconds()
    scripts = sorted({s for u in todo for s in u["scripts"]})
    troot = Path(a.trees or tempfile.mkdtemp(prefix="d3twin-"))
    trees = []
    for i in range(a.workers):
        d = troot / f"w{i}"
        if not d.exists():
            clone(d)
        trees.append(d)
    print(f"units={len(units)} todo={len(todo)} scripts={len(scripts)} trees={troot}", flush=True)
    # baselines for every script, spread over the trees
    qq = queue.Queue()
    for s in scripts:
        qq.put(s)

    def bw(tree):
        while True:
            try:
                s = qq.get_nowait()
            except queue.Empty:
                return
            b = get_base(s, tree, a.baseline_sha, secs)
            print(f"BASE {s} rc={b.rc} failed={b.failed} secs={b.seconds:.0f} fails={len(fails_of(b))}", flush=True)
    ts = [threading.Thread(target=bw, args=(t,)) for t in trees]
    [t.start() for t in ts]
    [t.join() for t in ts]
    null = {}
    byanchor = {m["anchor"]: m["file"] for m in inv}
    nfile = {}
    for u in todo:
        for s in u["scripts"]:
            nfile.setdefault(s, byanchor.get(u["anchor"], "custom_components/heatpump_optimizer/__init__.py"))
    nq = queue.Queue()
    for s in scripts:
        nq.put(s)

    def nw(tree):
        while True:
            try:
                s = nq.get_nowait()
            except queue.Empty:
                return
            null.update(null_controls([s], tree, a.baseline_sha, secs, nfile))
            print(f"NULL {s} {null[s]}", flush=True)
    ts = [threading.Thread(target=nw, args=(t,)) for t in trees]
    [t.start() for t in ts]
    [t.join() for t in ts]
    uq = queue.Queue()
    for u in todo:
        uq.put(u)
    wlock = threading.Lock()

    def uw(tree):
        while True:
            try:
                u = uq.get_nowait()
            except queue.Empty:
                return
            try:
                row = drive_unit(u, tree, inv, a.baseline_sha, secs, null)
            except Exception as e:  # noqa: BLE001 - a unit's crash is a row, not the run's end
                row = {"anchor": u["anchor"], "status": "error", "detail": repr(e)[:300]}
            with wlock, open(a.out, "a") as f:
                f.write(json.dumps(row) + "\n")
                f.flush()
            print(f"ROW {row['status']} {u['anchor']}", flush=True)
    ts = [threading.Thread(target=uw, args=(t,)) for t in trees]
    [t.start() for t in ts]
    [t.join() for t in ts]
    rows = [json.loads(l) for l in open(a.out)]
    c = {}
    for r in rows:
        c[r["status"]] = c.get(r["status"], 0) + 1
    for s, v in sorted(c.items()):
        print(f"RESULT {s}={v} units")
    print(f"RESULT null_killed={sum(v == 'killed' for v in null.values())} scripts")
    print("RESULT thread_factor=1.00 provisional")
    print(f"RESULT load1={load1()}")
    print(f"RESULT swapins={open('/proc/vmstat').read().split('pswpin ')[1].split()[0]}")


if __name__ == "__main__":
    main()
