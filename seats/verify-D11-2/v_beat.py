"""D11-s4-03, own harness. Run from the s4 worktree root: PYTHONPATH=tests/hastub python3 ~/verify-D11-2/v_beat.py
Metric: arms in which the shipped command line `beatd.py --self-test --no-mutants` (every case, not case 2 alone) changes HEAD or the branch tip of the
checkout it is run from. Arms: detached and behind; on a branch and behind; behind with one commit of its own (the pull-request shape); at origin/main."""
import os, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def arm(t, name):
    c = clone(f"{t}/{name}"); p = c / SEAT / "INSTRUMENTS.md"
    if name != "level":
        p.write_text(p.read_text() + "\nlater\n"); git(c, "commit", "-qam", "later main"); n = git(c, "rev-parse", "HEAD")
        git(c, "checkout", "-q", "--detach", SHA); git(c, "update-ref", "refs/remotes/origin/main", n)
    if name == "branch": git(c, "checkout", "-q", "-b", "review")
    if name == "owncommit": (c / "README.md").write_text("x"); git(c, "commit", "-qam", "own")
    a = git(c, "rev-parse", "HEAD"); rc, o = run([PY, "-I", f"{SEAT}/beatd.py", "--self-test", "--no-mutants"], c, 900); b = git(c, "rev-parse", "HEAD")
    print(name, "rc", rc, a[:9], "->", b[:9], "reflog", git(c, "reflog", "-1"), [l[:100] for l in o.split("\n") if l.startswith("FAIL") or "checks," in l], flush=True); return a != b
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t, ThreadPoolExecutor(4) as ex:
    N = ("detached", "branch", "owncommit", "level"); r = dict(zip(N, ex.map(lambda n: arm(t, n), N)))
for k, v in r.items(): print(f"RESULT moved_{k}={int(v)}")
tail()
