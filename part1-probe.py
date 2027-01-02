"""The tests of points 24, 3, 4 and 18 in FOUND.md, through the command line of the jobs.py beside it; it needs trial.py."""
import os, subprocess, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import jobs, trial
d = trial.world(3); J = H + "/jobs.py"
def cli(c, sid, *a):
    r = subprocess.run([sys.executable, "-B", J, *a], cwd=f"{d}/c{c}", capture_output=True, text=True, env={**os.environ, "CLAUDE_CODE_REMOTE_SESSION_ID": sid})
    return r.returncode, " / ".join((r.stdout + r.stderr[-200:]).strip().splitlines())[:150]
os.chdir(d + "/c0"); tip = jobs.commit(jobs.tree({"design.md": jobs.blob("x")}), "d"); jobs.push(("refs/heads/design/r13-a", None, tip))
B = lambda n, **h: trial.brief(d, n, **h)
def res(t): os.makedirs(d + "/o", exist_ok=True); open(d + "/o/RESULT.md", "w").write(t + "\n"); return d + "/o"
ok = f"Design review: approve {tip}"
print("18 add:", [cli(0, "lead", "add", n, B(n, Kind=k, Model="opus", Subject="r13-a", Head=h, **x))[0] for n, k, h, x in
      (("b1", "fix", "", {"Rank": "CP"}), ("b2", "fix", "", {"Silent": "1h"}), ("b3", "design review", tip[:10], {}), ("b4", "design review", "c" * 40, {}), ("b5", "fixx", "", {}))], "(1 = refused)")
jobs.lead(lambda names, at: ({**names, "broken.md": jobs.blob("Kind: fix\nModel: opus\nRank: CP\n\nx\n")}, "by hand", []))
cli(0, "lead", "add", "review-a", B("a", Kind="design review", Model="opus", Subject="r13-a", Head=tip))
print("18 take beside a broken brief:", cli(1, "rev", "take", "opus")[1][:24], "| board:", cli(0, "lead", "board"))
cli(0, "lead", "tell", "review-a", "STOP")
print("3  a stranger:", cli(2, "other", "done", "review-a", res(ok)))
print("4  done with an unread message:", cli(1, "rev", "done", "review-a", res(ok)))
cli(0, "lead", "tell", "review-a", "two"); os.chdir(d + "/c1"); os.environ["CLAUDE_CODE_REMOTE_SESSION_ID"] = "rev"
jobs.say("review-a", "cut before it prints"); print("4  after a cut call:", cli(1, "rev", "say", "review-a", "on"), "| then:", cli(1, "rev", "say", "review-a", "on"))
print("24 done:", cli(1, "rev", "done", "review-a", res(ok))[0]); cli(1, "rev", "say", "review-a", "still here"); print("24 board after a bare say:", cli(0, "lead", "board")[1])
cli(1, "rev", "say", "review-a", "again", res(f"Design review: revise {tip} class-open")); print("24 board after another RESULT.md:", cli(0, "lead", "board")[1])
print("24 done again:", cli(1, "rev", "done", "review-a", d + "/o")[0]); os.chdir(d + "/c0"); tipn = jobs.refs(jobs.JOB + "review-a")[jobs.JOB + "review-a"]
print("   close:", cli(0, "lead", "close", "review-a", tipn, "read")[0], "| delivered:", jobs.git("ls-remote", "origin", "refs/heads/design-verdict/r13-a")[41:])
