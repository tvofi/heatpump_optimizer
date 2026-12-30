#!/usr/bin/env python3
"""sessions_model.py [--mutants]: the writer/reviewer rule of section 2 as a small model, its cases and the replay list.
Not production code. `ask` is pure: rows in, (ok, reason, reports) out."""
import json, os, sys
OFF = frozenset(a[5:] for a in sys.argv[1:] if a.startswith("--no-"))  # parts of the rule removed, for the mutation control
BOT = ("bot:", "gh:dependabot[bot]")

def line(s, seats):
    """a session and every ancestor, or None where one is not on the dispatcher's list"""
    out = []
    while s != "root":
        if s in out: return None
        if s not in seats:
            return out if out and "parent" in OFF else None
        out.append(s); s = seats[s]["parent"]
        if s is None: return out if "parent" in OFF else None
    return out

def ask(own, writers, seats, review, frozen=(), merging=True):
    """own: own commits. writers: commit -> {topic, session}. seats: the dispatcher's list, session -> {parent, topics}.
    review: topic of the review whose verdict stands at (or carries to) this head, or None."""
    by, rep = {}, []
    for c in own:
        w = writers.get(c)
        if w is None:
            if c in frozen and "frozen" not in OFF: rep.append(f"{c}: writer unknown, before the switch"); continue
            if "missing" in OFF: continue
            return False, f"{c}: no writer row", rep
        s = w["session"]
        if s.startswith(("bot:", "gh:")): by[s] = []; continue
        if "listed" not in OFF and w["topic"] not in seats.get(s, {}).get("topics", ()): return False, f"{c}: {s} is not listed for {w['topic']}", rep
        l = line(s, seats)
        if l is None and "listed" not in OFF: return False, f"{c}: a parent of {s} is not recorded", rep
        by[s] = l or [s]
    if review is None:
        if by and not rep and all(s.startswith(BOT) for s in by): return True, "bot commits only, no reviewer owed", rep
        return (False, "no reviewer row", rep) if merging and "noreview" not in OFF else (True, "not reviewed yet", rep)
    rs = [s for s, v in seats.items() if review in v["topics"]]
    if not rs: return False, f"no listed session for {review}", rep
    for r in rs:
        l = line(r, seats)
        if l is None: return False, f"a parent of {r} is not recorded", rep
        for w, wl in by.items():
            if r == w and "same" not in OFF: return False, f"{r} wrote and reviewed", rep
            if w in l[1:] and "up" not in OFF: return False, f"{w}, parent of the reviewer, wrote", rep
            if r in wl[1:] and "down" not in OFF: return False, f"{r} is the parent of writer {w}", rep
    return True, f"{len(by)} writer(s), reviewer {rs}", rep

S = {"D": dict(parent="root", topics=["merge"]), "F": dict(parent="D", topics=["fix-a"]), "G": dict(parent="D", topics=["fix-b"]),
     "R": dict(parent="D", topics=["rev-1"]), "FR": dict(parent="F", topics=["rev-2"]), "H": dict(parent="R", topics=["fix-c"]),
     "N": dict(parent=None, topics=["rev-3", "fix-n"]), "O": dict(parent="GONE", topics=["rev-4"]), "R2": dict(parent="D", topics=["rev-5"]), "F2": dict(parent="D", topics=["rev-5", "fix-d"])}
w = lambda s, t: dict(session=s, topic=t)
A = {"c1": w("F", "fix-a")}
CASES = [
 ("another session of the same dispatcher reviews", ["c1"], A, "rev-1", {}, True),
 ("the writer reviews", ["c1"], A, "fix-a", {}, False),
 ("the reviewer was started by the writer", ["c1"], A, "rev-2", {}, False),
 ("the writer was started by the reviewer", ["c1"], {"c1": w("H", "fix-c")}, "rev-1", {}, False),
 ("the dispatcher resolved a merge by hand, its seat reviews", ["c1", "c2"], {**A, "c2": w("D", "merge")}, "rev-1", {}, False),
 ("a writer row is missing", ["c1", "c2"], A, "rev-1", {}, False),
 ("missing, but on the frozen list: reported", ["c1", "c2"], A, "rev-1", dict(frozen=("c2",)), True),
 ("the seat names a session the dispatcher never started", ["c1"], {"c1": w("X", "fix-a")}, "rev-1", {}, False),
 ("the seat names a listed session of another topic", ["c1"], {"c1": w("G", "fix-a")}, "rev-1", {}, False),
 ("the reviewer has no recorded parent", ["c1"], A, "rev-3", {}, False),
 ("a parent further up is not on the list", ["c1"], A, "rev-4", {}, False),
 ("the writer has no recorded parent", ["c1"], {"c1": w("N", "fix-n")}, "rev-1", {}, False),
 ("the review topic was started twice, one of the two wrote", ["c1"], {"c1": w("F2", "fix-d")}, "rev-5", {}, False),
 ("one of two writers reviews", ["c1", "c2"], {**A, "c2": w("G", "fix-b")}, "fix-b", {}, False),
 ("merge without a review", ["c1"], A, None, {}, False),
 ("gate before the review", ["c1"], A, None, dict(merging=False), True),
 ("bot commits only, no review", ["c1"], {"c1": w("bot:selftest-absorb", "")}, None, {}, True),
 ("bot and seat commits, no review", ["c1", "c2"], {**A, "c2": w("bot:claims-autofix", "")}, None, {}, False),
 ("outside author, reviewed", ["c1"], {"c1": w("gh:someone", "")}, "rev-1", {}, True),
 ("outside author, no review", ["c1"], {"c1": w("gh:someone", "")}, None, {}, False),
]
def run_cases():
    return [n for n, own, wr, rev, k, want in CASES if ask(own, wr, S, rev, **k)[0] is not want]
if "--mutants" in sys.argv:
    import subprocess
    for m in ("same", "up", "down", "missing", "frozen", "listed", "parent", "noreview"):
        o = subprocess.run([sys.executable, __file__, f"--no-{m}"], capture_output=True, text=True).stdout.strip().split("\n")[0]
        print(f"without {m:9} {o}")
    sys.exit()
bad = run_cases(); print(f"cases {len(CASES)}, wrong {len(bad)}: {bad}")
if OFF: sys.exit()
# the replay list. Who wrote is NOT on origin: it is the statement of the job text of design-r13-gate-three, applied to the newest own commit.
here = os.path.dirname(os.path.abspath(__file__))
rows = {d["pr"]: d for d in json.load(open(f"{here}/rows.json"))}; doors = {d["pr"]: d for d in json.load(open(f"{here}/doors.json"))}
REV = {4967: "9759c17b", 4962: "9759c17b", 4958: "9759c17b", 5017: "9759c17b", 5016: "9759c17b", 5019: "b0615071", 5021: "468ce5c4",
       5023: "2fef287d", 5026: "2fef287d", 5027: "2526e0bd", 5013: "b0615071", 5022: "2fef287d", 5024: "2fef287d", 4994: "a9abfc2c"}
WROTE = {4967, 4962, 4958, 5017, 5016, 5019, 5021}; OTHER = {5023, 5026, 5027}
print("pr     own  no rows (today)   rows as the job text states   gate green before the merge")
n = dict(rows=0, gate=0)
for pr, r in REV.items():
    own = [c["commit"] for c in rows[pr]["own"]]
    seats = {"D": dict(parent="root", topics=[]), "other": dict(parent="D", topics=["fix"]), r: dict(parent="D", topics=["rev", "fix"])}
    t0 = ask(own, {}, seats, "rev")[0]
    wr = {c: w("other", "fix") for c in own}
    if pr in WROTE: wr[own[0]] = w(r, "fix")
    ok, why, _ = ask(own, wr, seats, "rev")
    if pr not in WROTE | OTHER: why = "assumed another writer: " + why
    n["rows"] += not ok; n["gate"] += (not ok) and bool(doors[pr]["green_before"])
    print(f"#{pr}  {len(own):3}  {'pass' if t0 else 'refuse':16}  {'pass  ' if ok else 'refuse'} {why[:52]:54} {'yes' if doors[pr]['green_before'] else 'no'}")
print(f"refused by the rows at the merge call: {n['rows']} of {len(REV)}; refused if only `gate` had asked: {n['gate']}, since none of these merges waited for it")
