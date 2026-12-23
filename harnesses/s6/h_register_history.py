#!/usr/bin/env python3
"""Replay, read-only, every merge commit since the register was routed in which BOTH parents changed it.
usage: python3 out/h_register_history.py TREE_ROOT HISTORY_REPO TIP SCRATCH_DIR
Runs TREE_ROOT's driver and plain `git merge-file` on the three blobs."""
import io, contextlib, subprocess, sys, tempfile
from pathlib import Path
root, repo, tip, scratch = sys.argv[1:5]
sys.dont_write_bytecode = True
sys.path.insert(0, root + "/tools/merge")
import ledger_merge as M
F = "dev/audit/config/bugclasses.json"
def g(*a): return subprocess.run(["git", *a], cwd=repo, capture_output=True).stdout
merges = g("log", "--merges", "--format=%H %P", "14ca7bebc4.." + tip).decode().split("\n")
q = [(l.split()[0], l.split()[1], l.split()[2]) for l in merges if len(l.split()) == 3]
def blobs(specs):
    r = subprocess.run(["git", "cat-file", "--batch-check=%(objectname)"], cwd=repo, input="\n".join(specs).encode(), capture_output=True)
    return r.stdout.decode().split("\n")
pb = blobs([f"{c}:{F}" for m in q for c in m[1:]])
cand = [m for i, m in enumerate(q) if pb[2*i] != pb[2*i+1]]
n = dict(both_changed=0, driver_conflict=0, plain_conflict=0, driver_resolved_by_merge3=0, refused_format=0, driver_worse=0)
for m, a, b in cand:
    mb = g("merge-base", a, b).decode().strip()
    if not mb: continue
    t = [g("show", f"{c}:{F}") for c in (mb, a, b)]
    if t[0] in (t[1], t[2]): continue
    n["both_changed"] += 1
    with tempfile.TemporaryDirectory(dir=scratch) as td:
        ps = [Path(td) / s for s in "OAB"]
        def run(texts):
            for p, x in zip(ps, texts): p.write_bytes(x)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = M.run_driver(*map(str, ps), "7", F)
            return rc, err.getvalue()
        for p, x in zip(ps, t): p.write_bytes(x)
        plain = subprocess.run(["git", "merge-file", "-p", str(ps[1]), str(ps[0]), str(ps[2])], capture_output=True).returncode != 0
        rc, msg = run(t)
        fmt = "own JSON format" in msg
        for k, v in (("plain_conflict", plain), ("driver_conflict", rc != 0), ("driver_worse", rc != 0 and not plain),
                     ("driver_resolved_by_merge3", "resolved" in msg), ("refused_format", fmt), ("conflict_format", rc != 0 and fmt)):
            n[k] = n.get(k, 0) + v
        if rc != 0 and fmt:
            n["conflict_format_clean_if_newline"] = n.get("conflict_format_clean_if_newline", 0) + (run([x.rstrip(b"\n") + b"\n" for x in t])[0] == 0)
print("merges_scanned", len(q), n)
