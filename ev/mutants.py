"""Reviewer's mutants of the delta b5bc7cb2..50a225b2, each in its own clone, killed by the edited file's own self-test. argv: checkout, scratch, slow|fast"""
import subprocess, sys, re, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
src, tmp, slow = sys.argv[1], Path(sys.argv[2]), sys.argv[3] == "slow"
S = "tools/audit/seat/"
R, Y, B, ST, C = S+"roster_edit.py", S+"roster_sync.py", S+"body_push.sh", S+"state_docs.py", S+"cloud_dispatch.py"
DROP = '        run(["git", "-C", str(checkout), "update-ref", "-d", f"refs/remotes/origin/{branch}", tip])\n'
M = [
 ("null: no edit, roster_edit", R, "", ""),
 ("roster: the stale tracking ref is not dropped", R, DROP, ""),
 ("roster: the dropped tip is not kept, so a reused worktree reads as unpushed", R, '        run(["git", "-C", str(checkout), "update-ref", f"{GONE_REFS}{branch}", tip])\n', ""),
 ("roster: a plain push, no lease", R, 'f"--force-with-lease=refs/heads/{branch}:{tip}", "origin", refspec', '"origin", refspec'),
 ("roster: any fetch failure read as a missing ref", R, 'if MISSING_REF not in str(e):\n            raise\n    tip = tracked_tip', 'if False:\n            raise\n    tip = tracked_tip'),
 ("roster: the lost race is not followed by a fetch that drops the ref", R, '        fetch_branch(checkout, branch)\n        now =', '        now ='),
 ("sync: the stale ref is not dropped", Y, 'roster_edit.fetch_branch(a.checkout, branch)  # none', 'subprocess.run(["git", "-C", str(a.checkout), "fetch", "-q", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}"], capture_output=True)  # none'),
 ("body: a plain push, no lease", B, '"--force-with-lease=refs/heads/$REF:$tip" origin', 'origin'),
 ("body: a kept body pushed with no lease", B, '"--force-with-lease=refs/heads/$kref:$kt" origin', 'origin'),
 ("state: a plain push, no lease", ST, 'f"--force-with-lease=refs/heads/{state_ref}:{prev or \'\'}", "origin"', '"origin"'),
 ("cloud: _publish pushes with no lease", C, '"push", "-q", _lease(ref, tip), "origin", f"{commit}:refs/heads/{ref}")', '"push", "-q", "origin", f"{commit}:refs/heads/{ref}")'),
 ("cloud: publish_tree_updates pushes with no lease", C, '"push", "-q", _lease(ref, tip), "origin", f"{commit}:refs/heads/{ref}"],', '"push", "-q", "origin", f"{commit}:refs/heads/{ref}"],'),
]
if slow: M = [("bus: a plain push, no lease", S+"bus.sh", '"--force-with-lease=refs/heads/$fam/$pr:$tip" "$REMOTE"', '"$REMOTE"')]
def one(i_m):
    i, (name, f, a, b) = i_m; t0 = time.time()
    d = tmp / f"m{'s' if slow else ''}{i}"
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, str(d)], check=True, capture_output=True)
    head = subprocess.run(["git", "-C", src, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["git", "-C", str(d), "checkout", "-q", "--detach", head], check=True)
    p = d / f; t = p.read_text()
    if a:
        if t.count(a) != 1: return f"NOT-APPLIED {name}: {t.count(a)} sites"
        p.write_text(t.replace(a, b))
    r = subprocess.run((["bash"] if f.endswith(".sh") else ["python3", "-I"]) + [f, "--self-test"], cwd=d, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    out = (r.stdout + r.stderr).splitlines()
    red = [x.strip()[:150] for x in out if re.match(r"\s*(FAIL|not ok|NOT OK|BAD)\b", x)] or [x.strip()[:150] for x in out[-1:]]
    return f"{'KILLED' if r.returncode else 'GREEN'} {name} (rc {r.returncode}, {time.time()-t0:.0f}s)" + "".join(f"\n    {x}" for x in red if r.returncode)
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(one, enumerate(M)): print(x, flush=True)
