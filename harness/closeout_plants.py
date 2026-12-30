"""Reviewer's own: plant one stray file in a throwaway repository and ask closeout.run --apply whether round 12 may close.
usage: python3 closeout_plants.py <checkout>. Nothing outside the temporary directory is written: the run is cut at snapshot(), before any ref is planned."""
import sys, pathlib, tempfile, subprocess, json, types
root = pathlib.Path(sys.argv[1]).resolve()
for p in ("tools/audit/seat", "tools/audit/seat/lib", "tests"): sys.path.insert(0, str(root / p))
import closeout as co
from throwaway_git import throwaway_git_init
class Passed(Exception): pass
def cut(c): raise Passed
co.snapshot = cut
tmp = pathlib.Path(tempfile.mkdtemp()); origin, seat = tmp / "o.git", tmp / "s"
throwaway_git_init(origin, "-q", "--bare"); env = throwaway_git_init(seat, "-q", "-b", "main")
def g(*a):
    r = subprocess.run(["git", *a], cwd=seat, env=env, capture_output=True, text=True); assert not r.returncode, r.stderr; return r.stdout
R = "dev/programme/rosters/wave-r12-groups.json"
def put(f, t="x\n"): (seat / f).parent.mkdir(parents=True, exist_ok=True); (seat / f).write_text(t); g("add", f)
def roster(open_=()): return {"groups": [{"group": "R12-CLOSEOUT-CLEANUP", "resume": {"stage": "not-started"}}, {"group": "R12-A", "resume": {"stage": "done"}}] + [{"group": x, "resume": {"stage": "not-started"}} for x in open_]}
g("remote", "add", "origin", str(origin)); put(R, json.dumps(roster()))
for f in ("HANDOVER.md", "RULINGS.md", "register/a.md", "delivery/1.md", "rosters/critical-path.json"): put("dev/programme/" + f)
for d in ("PLAN-TABLE.md", "FLOW-BOARD.md", "RESUME-CURRENT.md", "NEXT-SESSION-PROMPT.md"): put("dev/archive/rounds/round12/state/" + d)
g("commit", "-qm", "base"); g("push", "-q", "origin", "main"); g("fetch", "-q", "origin"); base = g("rev-parse", "HEAD").strip()
def ctx(ros):
    a = types.SimpleNamespace(repo="o/r", remote="origin", main="origin/main", roster_file=R, seats_root=[str(tmp / "x")], orch_root=str(tmp / "y"), keep_orch=[], report_dir=str(tmp / "rep"), successor="", issues_file="", verdicts_drained=True, checkout=str(seat))
    return co.Ctx(a, ros)
def ask(ros):
    out = []
    try: rc = co.run(ctx(ros), True, out.append); return f"REFUSED rc={rc}", out
    except Passed: return ("WARNED, goes on" if any("WARNING" in o for o in out) else "goes on, silent"), out
def plant(want, f):
    g("reset", "-q", "--hard", base); put(f); g("commit", "-qm", "plant"); g("push", "-qf", "origin", "main"); g("fetch", "-q", "origin")
    got, out = ask(roster()); named = any(f in o for o in out)
    print(f"{'ok  ' if got.startswith(want) and (want != 'REFUSED' or named) else 'MISS'} {got:18} {f}")
print("null control:", ask(roster())[0]); print("open group R12-B:", ask(roster(["R12-B"]))[0])
print("-- three planted faults it must refuse")
for f in ("dev/programme/triage/r12-roundend.md", "dev/programme/round12/state/FLOW-BOARD.md", "dev/programme/rosters/wave-r11-groups.json"): plant("REFUSED", f)
print("-- the same fault, spelled otherwise")
for f in ("dev/programme/r12-plan.md", "dev/programme/triage/round12/roundend.md", "dev/programme/triage/round-12-roundend.md", "dev/programme/rosters/r12-notes.json", "dev/programme/proposals/r12-proposals.md", "dev/programme/round11/state/FLOW-BOARD.md", "dev/programme/triage/r11-roundend.md", "dev/programme/carries/r12-carry.json"): plant("REFUSED", f)
print("-- null: files that must not refuse")
for f in ("dev/programme/register/r12-audit.md", "dev/programme/delivery/r12.md", "dev/programme/triage/issue-5012.md", "dev/programme/carries/carry-1774.json"): plant("goes on", f)
# the tree under review, asked for its own round
c = types.SimpleNamespace(main="HEAD", git=lambda *a, **k: subprocess.run(["git", *a], cwd=root, capture_output=True, text=True))
print("-- this tree, round 12: refuses for", co.living_round_docs(c, 12), "warns for", co.unclassified_programme_docs(c, 12))
