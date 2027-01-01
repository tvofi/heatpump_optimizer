"""D11-s4-06, own harness. Run from the s4 worktree root: python3 ~/verify-D11-2/v_replay.py
Metric: for 2 pull requests of 2 commits each, rows a healthy run prints that are missing or judged against the wrong base, against the failures the script counts.
`gh` and the predictor's `python3` are shims; the predictor shim logs the --base it was given."""
import os, pathlib, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
GH = r'''case "$*" in *check-runs*) k=checks;; */commits*) k=commits;; *".merged "*|*".merged") k=merged;; *) k=pr;; esac
[ $k = "$FK" ] && { echo 502 >&2; exit 1; }
case $k in pr) echo $B;; merged) echo true;; commits) echo $A; echo $B;; checks) printf 'closures\tsuccess\n';; esac'''
bad = 0
with tempfile.TemporaryDirectory() as t:
    c = clone(t + "/c"); (c / "x").write_text("1"); git(c, "add", "-A"); git(c, "commit", "-qm", "1"); A = git(c, "rev-parse", "HEAD")
    (c / "x").write_text("2"); git(c, "commit", "-qam", "2"); B = git(c, "rev-parse", "HEAD")
    d = shim(t + "/bin", "gh", GH); shim(d, "python3", 'echo "$3" >>$L\n')
    for k in ("none", "pr", "merged", "commits", "checks"):
        L = f"{t}/log-{k}"; open(L, "w").close(); rc, o = run(["bash", f"{SEAT}/ci_predict_replay.sh", f"{t}/s-{k}", "1", "2"], c, 60, PATH=f"{d}:{os.environ['PATH']}", FK=k, A=A, B=B, L=L)
        rows = len(re.findall(r"closures:", o)); n = int(re.search(r"failures[^:]*: (\d+)", o).group(1)); bases = set(open(L).read().split())
        print(k, "rc", rc, "rows", rows, "counted", n, "bases", [b[:12] for b in bases])
        if k != "none": bad += n == 0 and rc == 0 and (rows < 4 or bases != {B + "^1"})
print(f"RESULT uncounted_failure_kinds={bad} of 4"); tail()
