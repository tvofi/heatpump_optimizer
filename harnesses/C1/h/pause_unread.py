"""Harness: ci_pause.CiPause.poll when a candidate PR's comments cannot be read (gh rc 1) and when one is a fork.
RESULT <arm> cancels=<list>  (key: the fake train's POSTed actions/runs/<id>/cancel paths)."""
import sys, json, tempfile, datetime
from pathlib import Path
sys.path.insert(0, "tools/audit/seat"); import ci_pause as CP, ci_priority, roster_lib as rl
NOW = 1_800_000_000.0
iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).isoformat().replace("+00:00", "Z")
setting = {**ci_priority.load_setting(), "priority_cancel": True}
roster = {"groups": [{"group": "LOWER", "resume": {"branch": "fix/lower"}, "class": "instrument"}]}
class Fake:
    def __init__(s, state, fork=False, unread=False):
        s.state, s.repo, s.posts, s.logs, s.fork, s.unread = Path(state), "o/r", [], [], fork, unread
    def wall(s): return NOW
    def log(s, x): s.logs.append(x)
    def protected_prs(s): return set()
    def run(s, cmd):
        c = " ".join(cmd)
        if "-X POST" in c: s.posts.append(c.split("repos/o/r/")[1]); return 0, ""
        if "/pulls?state=open" in c: return 0, json.dumps({"n": 13, "sha": "f" * 40, "ref": "fix/lower", "fork": s.fork})
        if "/comments" in c: return (1, "") if s.unread else (0, json.dumps([[{"body": "hello"}]]))
        if "/actions/runs?head_sha=" in c: return 0, "5"
        return 1, ""
for arm, kw in (("comments readable, no verdict (null)", {}), ("comments unreadable", {"unread": True}), ("fork PR", {"fork": True})):
    with tempfile.TemporaryDirectory() as td:
        f = Fake(td, **kw); p = CP.CiPause(f, setting, (roster, set()), inherited=lambda h: (0, "CLEAR"))
        p.poll([{"status": "queued", "started_at": iso(NOW - 6 * 60)}], "a" * 40)
        print(f"RESULT {arm}: cancels={f.posts}")
