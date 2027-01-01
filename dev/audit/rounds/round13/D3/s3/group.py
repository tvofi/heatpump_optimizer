#!/usr/bin/env python3
"""Whole-script runs of the real gate scripts over GROUPS of survivors written to disk, bisected on red.
Metric: a survivor SURVIVES script S when S stays at its baseline failure count with the survivor's source
line on disk, alone or beside other survivors; a group that turns S red is halved until single mutants are KILLED.
A red pair whose halves are both green is reported INTERACTION and each member is driven alone.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/group.py <work dir> <ids.json> <script[,script...]> <jobs>
Hooks tests/mutation_table.py:run_script/killed; null control: the empty group first, on every tree. Baseline 9b111749."""
import concurrent.futures as cf, json, os, queue, subprocess, sys
sys.path.insert(0, "tests")
import mutation_table as mt
from pathlib import Path
W, ids, scripts, jobs = os.path.abspath(sys.argv[1]), json.load(open(sys.argv[2])), sys.argv[3].split(","), int(sys.argv[4])
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
M = {m["id"]: m for m in json.load(open(f"{W}/mutants.json"))}
os.makedirs(f"{W}/real", exist_ok=True)
def clone(d):
    """A worktree at HEAD less the files this export leaves out (mt.clone_tree cannot tar a deleted path)."""
    git = lambda *a: subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout  # noqa: E731
    git("worktree", "add", "--detach", "--quiet", str(d), "HEAD")
    for f in git("ls-files", "-z", "--deleted").split("\0"):
        if f: (d / f).unlink(missing_ok=True)
    return d
trees = queue.Queue()
for k in range(jobs):
    d = Path(f"{W}/tree{os.getpid()}-{k}"); trees.put(clone(d))
LIMIT = {}  # script -> seconds: four times its own baseline here, never under three minutes
def run(script, group):
    t = trees.get()
    try:
        by = {}
        for i in group: by.setdefault(M[i]["file"], []).append(M[i])
        src = {}
        for f, ms in by.items():
            src[f] = (t / f).read_text(); L = src[f].splitlines()
            for m in ms:
                assert L[m["line"] - 1] == m["old"]; L[m["line"] - 1] = m["new"]
            mt._write_dropping_bytecode(t / f, "\n".join(L) + "\n")
        try:
            args, env = mt.drive_spec(script, REF)
            return mt.run_script(script, t, LIMIT.get(script, 3600), args, env)
        finally:
            for f, s in src.items(): mt._write_dropping_bytecode(t / f, s)
    finally:
        trees.put(t)
def rounds(todo):
    """Split so that no two mutants of one group share a line."""
    out = []
    for i in todo:
        key = (M[i]["file"], M[i]["line"])
        g = next((g for g in out if key not in g[1]), None)
        if g is None: g = ([], set()); out.append(g)
        g[0].append(i); g[1].add(key)
    return [g[0] for g in out]
def solve(script, base, group, fo):
    r = run(script, group)
    print(f"{script} n={len(group)} rc={r.rc} failed={r.failed} {r.seconds:.0f}s", flush=True)
    if r.timed_out:
        v = "HANG" if len(group) == 1 else "TIMEOUT"
    elif not mt.killed(script, r, base):
        v = "SURVIVED"
    elif len(group) == 1:
        v = "KILLED"
    else:
        h = len(group) // 2
        a, b = solve(script, base, group[:h], fo), solve(script, base, group[h:], fo)
        if not a and not b: print("INTERACTION", script, group, flush=True)
        return True
    if v != "TIMEOUT" or len(group) == 1:
        for i in group: print(json.dumps({"id": i, "v": v, "script": script, "exit": r.rc, "group": len(group)}), file=fo, flush=True)
        return v in ("KILLED", "HANG")
    h = len(group) // 2
    return solve(script, base, group[:h], fo) | solve(script, base, group[h:], fo)
def one(script):
    with open(f"{W}/real/{Path(script).stem}.jsonl", "a") as fo:
        # GREEN_BASE=<seconds>: forkmut.py's record of this script was this tree's null control (rc 0, no failed check)
        base = mt.ScriptRun(0, 0, float(os.environ["GREEN_BASE"]), "", "") if "GREEN_BASE" in os.environ else run(script, [])
        LIMIT[script] = max(180, int(4 * base.seconds))
        print(f"BASE {script} rc={base.rc} failed={base.failed} {base.seconds:.0f}s", flush=True)
        for g in rounds(ids): solve(script, base, g, fo)
with cf.ThreadPoolExecutor(jobs) as ex:
    for f in [ex.submit(one, s) for s in scripts]: f.result()
while not trees.empty(): mt.drop_tree(trees.get())
print("GROUP DONE", flush=True)
