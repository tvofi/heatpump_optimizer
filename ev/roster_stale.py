"""Reviewer's arm: roster_edit.write_roster over a branch deleted on the remote, whose tracking ref (with an address in its history) is still here.
Only the lint, the triage gate and the roster lookup are stubbed. Local bare repository. argv: seat dir"""
import os, sys, subprocess, tempfile, json
from pathlib import Path
sys.path.insert(0, sys.argv[1]); import roster_edit as re_
os.environ.update(GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
for w in ("AUTHOR", "COMMITTER"): os.environ[f"GIT_{w}_NAME"] = "t"; os.environ[f"GIT_{w}_EMAIL"] = "1+t@users.noreply.github.com"
re_.lint_gate = lambda *a: (True, ""); re_.triage_refusal = lambda *a: None; re_.roster_lib.roster_path = lambda *a: "r.json"
re_.added_texts = lambda *a: []; re_.added_resume = lambda *a: []; re_.ruling_reader = lambda *a: None
def g(d, *a): return subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, text=True).stdout.strip()
def arm(label, deleted, hook=False, text="to alice@" + "mail.se\n", repair=False):
    with tempfile.TemporaryDirectory() as t:
        o, c = t + "/o.git", t + "/c"; subprocess.run(["git", "init", "-q", "--bare", "-b", "main", o], check=True); subprocess.run(["git", "init", "-q", "-b", "main", c], check=True)
        g(c, "remote", "add", "origin", o); Path(c, "r.json").write_text(json.dumps({"n": 0}, indent=1)); g(c, "add", "-A"); g(c, "commit", "-qm", "b"); g(c, "push", "-q", "origin", "main")
        g(c, "checkout", "-q", "-b", "ed"); Path(c, "old.log").write_text(text); g(c, "add", "-A"); g(c, "commit", "-qm", "e"); g(c, "push", "-q", "origin", "ed"); g(c, "fetch", "-q"); g(c, "checkout", "-q", "main")
        if deleted: g(o, "update-ref", "-d", "refs/heads/ed")
        if hook:
            import content_guard, shutil
            for d in (c,): Path(d, "tools/audit/seat").mkdir(parents=True); [shutil.copy(Path(sys.argv[1], f), Path(d, "tools/audit/seat", f)) for f in ("content_guard.py", "ref_privacy.py")]
            g(c, "add", "-f", "tools"); g(c, "commit", "-qm", "guard"); g(c, "push", "-q", "origin", "main"); content_guard.install(c)
        kw = dict(checkout=c, roster_ref="main", branch="ed", roster_path="r.json"); import inspect; re_.fetch_target(**{k: v for k, v in kw.items() if k in inspect.signature(re_.fetch_target).parameters}); f = "returned"  # the head's own fetch step, which main() and roster_queue run first
        if repair and not g(c, "ls-remote", "origin", "refs/heads/ed"): g(c, "update-ref", "-d", "refs/remotes/origin/ed")
        held = bool(g(c, "for-each-ref", "refs/remotes/origin/ed"))
        def edit(r, rel): r["n"] += 1; return True
        try: rc = re_.write_roster(c, "main", "ed", t + "/wt", None, "m", True, c, "x", edit)
        except re_.Refuse as e: rc = "Refuse " + str(e)[:150]
        out = subprocess.run(["git", "-C", o, "log", "--format=%h", "ed", "--", "old.log"], capture_output=True, text=True).stdout.split()
        print(f"{label}: fetch {f}; stale ref held {held}; write rc {rc}; leak on origin after: {bool(out)}")
arm("null, branch live and holding the address", False)
arm("branch deleted on the remote, still tracked", True)
arm("the same, the pre-push hook installed", True, hook=True)
arm("the same, hook installed, a host path in place of the address", True, hook=True, text="at /ho" + "me/alice/x\n")
arm("repair sketch: the tracking ref dropped when the remote has no such branch", True, repair=True)
import state_docs
with tempfile.TemporaryDirectory() as t:
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", t + "/o"], check=True); subprocess.run(["git", "init", "-q", "-b", "main", t + "/c"], check=True); c = t + "/c"
    g(c, "remote", "add", "origin", t + "/o"); g(c, "commit", "-q", "--allow-empty", "-m", "b"); g(c, "push", "-q", "origin", "main:st"); g(c, "fetch", "-q"); g(t + "/o", "update-ref", "-d", "refs/heads/st")
    print("state_docs.fetched_tip of a deleted, still tracked ref:", state_docs.fetched_tip(c, "st"))
