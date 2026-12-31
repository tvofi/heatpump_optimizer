Fix review: blocked 7bd0663738878fcb7050eecd8ee77c709d2cd305 class-open: plan_audit.reduced_roster reads missing work as done when the group a carry moved to is dropped without holding its text

# Review of r13-derived-done, round 3 (the delta bbe40a7bbf to 7bd0663738)

One thing blocks: C2 is answered for its two rows, and the way it was answered opens a new case in the same function. C1 and C3 are answered. `mark-carry` is sound. T5 and W11 hide nothing of this change. The join with main is clean.
The new case comes from the previous review's trial patch (a6b7667cec), which the builder took over as written. A tested replacement for `reduced_roster` and its fixtures is at the end.
No bus nonce was given. Every harness here is the reviewer's own. The rule for dismissed and moved carries was taken as settled, pending the owner's word.

## Blocking

### C2 again. The reduced roster drops a moved carry without asking whether it was settled
`reduced_roster` drops a merged group's carry when its destination exists and is outside `keep`. It does not ask whether that destination holds the text. If it does not, the whole roster reads the group open and the reduced one reads it done. Since this delta that covers `carries-open` groups too, which is the stage every unproven group has once the roster is read.

Each cell is (rule, planner) for group A, read as `project` does it: derived, reduced, written, derived again. A also holds one proven carry of its own.

| case | whole | reduced, bbe40a7bbf | reduced, head | with the patch |
|---|---|---|---|---|
| carry moved to a group that never was | open, open | open, open | open, open | open, open |
| `carries-open`, all answered, OUT holds the text | open, done | open, open | open, done | open, done |
| OUT no longer holds the text | open, open | open, open | **open, done** | open, open |
| ring A to OUT to A | open, open at head | done, done | **open, done** | open, open |
| chain A to B to OUT, B kept, OUT holds the text | done, done | open, open | **open, open** | done, done |

The third and fourth rows are missing work read as done; the third was right before this delta. The fifth is finished work put back into the floor, and is older than this delta.
Null control and size: 3000 random rosters of five groups, a random half of the open groups dropped. Planner verdicts that differ from the whole roster's:

| | bbe40a7bbf | head | with the patch |
|---|---|---|---|
| open in the whole, done in the reduced | 0 | 416 | 0 |
| done in the whole, open in the reduced | 497 | 124 | 0 |

It is reachable: `kept_in_floor` keeps A at rank 1 and drops an open OUT at rank 2, and `drop-carry` on OUT is enough to lose the text. The effect is on projection B, so on the floor cost the plan audit reports. I drove the function and the planner's graph, not a whole objective check. No branch deletion or merge reads this function.
The patch drops a moved carry only when the whole roster holds its text. Such a carry proves nothing, so removing it cannot change the answer; any other stays and keeps the group open. With it `plan_audit --self-test` passes (116 checks, 0 failed).
Carry: dismissed: to be fixed in this change before merge

## 1. C1 to C3

**C1: answered.** (rule, planner) agree in every row.

| shape | at bbe40a7bbf | at head |
|---|---|---|
| ring of two, ring of three, a move to itself | done | open |
| chain that runs into a ring: A to B to C to B | all done | all open |
| chain A to B to C, C holds the text | A, B done | A, B done |
| the same, C has dropped it | A done, B open | A, B open |
| ring with a way out: B moved it to A and also to D, which holds it | A, B done | A done, B open |

In the last row B stays open because its move back to A holds nothing without B; that is the safe side.
On the 3000 random rosters I compared the rule with a separate walk over the moves: 1673 disagreements at bbe40a7bbf, 0 at head.

**C2:** both rows named last time are right at head; see above for what is not.

**C3: answered.** I took each new condition away and ran the changed file's self-test. All 14 turn it red.

| condition removed | red |
|---|---|
| ring guard | yes, by a RecursionError and no FAIL line |
| a moved text followed on; a text its holder keeps | 1 and 2 FAIL lines |
| missing `origin/main` in `no_history` | 1 |
| `mark_unproven`: history, sha shape, files | 1 each |
| `mark-carry`: any mark replaceable; none replaceable | 2 and 2 |
| `record-commit` sha test | 2 |
| `prune_refs`: `done_group_branches` raw; `main` raw | 1 and 1 |
| `reduced_roster`: `carries-open`; unknown destination | 1 and 1 |

## 2. `mark-carry` over a mark
**A true mark is not lost.** A proving mark is refused, also when written as a short sha, and nothing can be replaced in a shallow clone. Where one is replaced, its text stays in front of the new one.
**A false mark cannot be made to look proven.** Only an `implemented` mark can follow an `implemented` one, and the rule then judges the new sha by itself: a wrong sha over a wrong sha stays `carries-open`. Dismissing or moving a marked carry is still refused.
Two replacements of a once-true mark are possible. After `set-files` has moved the group's files the old commit no longer proves it, so replacing it is right. The other is the note below.

Note: harness: where git cannot read what a commit changed (a damaged clone), `mark_unproven` answers True, though its text says False where that cannot be said. A proving mark could then be replaced; the group reads open, and the old mark stays in the text. It was so at bbe40a7bbf too.
Carry: dismissed: the damage is on the safe side and the old mark is kept

Note: paperwork: `instruments/roster_edit.py.md` still names only a sha that is not on main as the case for `mark-carry`; `roster_lib.py.md` has both cases.
Carry: dismissed: one phrase to add with the C2 repair

## 3. T5 and W11
They hide nothing of this change. `roster_edit`'s self-test collects its failures and prints them at the end. Under both plants a later step asks for a branch the refused write never made, the run ends there, and the collected failures are never printed. The merge base with main gives the same crash.
I printed each check as it ran:

| plant | checks reached before the crash | already false |
|---|---|---|
| T5 | 271 of 346 | 37, the triage gate checks T5 is meant to break among them |
| W11 | 271 of 346 | 15, the host path checks W11 is meant to break among them |

So both plants are caught. The checks on `mark-carry`, `record-commit` and derived done run before the crash, and none of them is false. The driver counts both as having no FAIL line, so its exit code stays 1 whatever else happens.

Note: harness: `roster_edit`'s self-test loses its collected failures when it crashes, so the driver cannot pass for T5 and W11. Older than this change.
Carry: dismissed: not of this change; printing each failure at once would close it

## 4. Joined with main
Main moved during the review. I joined the head with 3e0d92eee2 and with b0e2612e2a: no conflict in either.
- With b0e2612e2a, rc 0: self-tests of `roster_lib`, `plan_audit`, `prune_refs`, `roster_edit`; `tests/structure.py`, `policy_lint.mjs`, `brief_lint.mjs`.
- With 3e0d92eee2, rc 0: the same, and the self-tests of `postmerge`, `beat_jobs`, `closeout`, `loop_ledger`, `orchestrator_tick`, `round_metrics`, `sweep_gantt`, `replan`, `group_costs`. My harness gives the same answers there as at head.
- No version, notes, budget, claim or production file is in the diff.

Not run: the gate, prepr.sh, the lint with `--pr-body` (red history not read here), `carry_audit.py check` on this text, and the full run of the 113 plants (C6, T5 and W11 only, at both ends).

## Patch for C2
```diff
diff --git a/tools/audit/seat/plan_audit.py b/tools/audit/seat/plan_audit.py
index 4a8a00315c..883e847435 100644
--- a/tools/audit/seat/plan_audit.py
+++ b/tools/audit/seat/plan_audit.py
@@ -520,15 +520,19 @@ def kept_in_floor(block: dict, projected: dict) -> set[str]:
 
 
 def reduced_roster(roster: dict, keep: set[str]) -> dict:
-    """`roster` less the groups outside `keep`. A done group's carry moved to one of
-    those goes too: with its destination gone it would read the group open."""
-    known = roster_lib.groups_of(roster)
+    """`roster` less the groups outside `keep`. A merged group's moved carry that the
+    whole roster holds goes too: with its destination gone it would read the group
+    open. One nobody holds stays, so missing work stays open."""
+    groups = roster_lib.groups_of(roster)
+
+    def settled(g: dict, c: str) -> bool:
+        kind, to = roster_lib.carry_mark(c) or ("", "")
+        return kind == "moved" and roster_lib._held(roster_lib.carry_text(c), to, groups, {g["group"]})
 
     def kept(g: dict) -> dict:
         if (g.get("resume") or {}).get("stage") not in roster_lib.DONE_STAGES + ("carries-open",) or not g.get("carry"):
             return g
-        marks = [(c, roster_lib.carry_mark(c) or ("", "")) for c in g["carry"]]
-        return {**g, "carry": [c for c, (kind, to) in marks if kind != "moved" or to in keep or to not in known]}
+        return {**g, "carry": [c for c in g["carry"] if not settled(g, c)]}
     return {**roster, "groups": [kept(g) for g in roster.get("groups") or [] if g.get("group") in keep]}
 
 
@@ -1322,17 +1326,13 @@ def self_test() -> int:
     t("the reduced roster filters entries by name and keeps the rest of the file",
       [g["group"] for g in reduced_roster(roster, {"G1", "OLD"})["groups"]] == ["G1", "OLD"]
       and reduced_roster(roster, set())["cutover"] == 1)
-    with_moves = {"groups": [{"group": "G", "resume": {"stage": s}, "carry": ["a [moved: G2]", "b [moved: OUT]", "c"]}
-                             for s in ("done", "in-progress")] + [{"group": "OUT"}]}
-    t("the reduced roster drops a done group's carry moved to a dropped group, and no other",
-      [g["carry"] for g in reduced_roster(with_moves, {"G", "G2"})["groups"]]
-      == [["a [moved: G2]", "c"], ["a [moved: G2]", "b [moved: OUT]", "c"]])
-    rows = {"groups": [{"group": "NEVER", "resume": {"stage": "done"}, "carry": ["a [moved: WAS]"]},
-                       {"group": "HELD", "resume": {"stage": "carries-open"}, "carry": ["a [moved: OUT]", "c"]},
-                       {"group": "OUT"}]}
-    got = [g["carry"] for g in reduced_roster(rows, {"NEVER", "HELD"})["groups"]]
-    t("the reduced roster keeps a carry moved to no group, so missing work stays open", got[0] == ["a [moved: WAS]"], repr(got))
-    t("the reduced roster drops a carries-open group's carry moved to a dropped group", got[1] == ["c"], repr(got))
+    stages = {"DONE": "done", "MERGED": "carries-open", "LIVE": "in-progress"}
+    moves = ["a [moved: OUT]", "b [moved: OUT]", "a [moved: WAS]", "a [moved: MID]", "c"]
+    rows = {"groups": [{"group": n, "resume": {"stage": s}, "carry": list(moves)} for n, s in stages.items()]
+            + [{"group": "MID", "resume": {"stage": "done"}, "carry": ["a [moved: OUT]"]}, {"group": "OUT", "carry": ["a"]}]}
+    got = {g["group"]: g["carry"] for g in reduced_roster(rows, {*stages, "MID"})["groups"]}
+    t("the reduced roster drops a merged group's moved carry the whole roster holds, and keeps one nobody holds",
+      got == {"DONE": moves[1:3] + ["c"], "MERGED": moves[1:3] + ["c"], "LIVE": moves, "MID": []}, repr(got))
 
     def plan_of(groups: dict, cp: float, wall: float, blob: str = "b0", version: str = "1.0.0") -> dict:
         return {"generated": {"roster_blob": blob, "start": when(0), "version": version,
```

## Harness (arguments: the checkout to drive, the number of random rosters)
```python
"""Reviewer's own harness, round 3. Argument: the checkout to drive, then the seed count."""
import contextlib, io, json, os, random, subprocess, sys, tempfile
from pathlib import Path
TREE = Path(sys.argv[1]).resolve(); N = int(sys.argv[2])
sys.path[:0] = [str(TREE / p) for p in ("tools/audit/seat", "tools/plan", "tools/audit")]
import plan_audit, replan, roster_edit as E, roster_lib as L
env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
td = tempfile.mkdtemp()
def g(*a):
    return subprocess.run(["git", "-C", td, "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True, check=True, env=env).stdout.strip()
def commit(n):
    (Path(td) / n).write_text(n); g("add", n); g("commit", "-qm", n); return g("rev-parse", "HEAD")
g("init", "-q", "-b", "main"); commit("base"); sha = commit("a.py"); other = commit("other.py")
g("checkout", "-qb", "recut", sha); (Path(td) / "a.py").write_text("again"); g("commit", "-qam", "lost"); lost = g("rev-parse", "HEAD")
g("checkout", "-q", "main"); g("update-ref", "refs/remotes/origin/main", "main")
NAME = "wave-r13-groups.json"; OWN = f"own [implemented: {sha}]"
def grp(n, carry, stage="done"):
    return {"group": f"R13-{n}", "brief": "b", "size": "S", "files": ["a.py"], "carry": carry, "issues": [], "after": [],
            "resume": {"stage": stage, "commit": sha, "pr": 1, "branch": "b"}}
real_touched, cache = L._touched, {}
def derive(groups):
    r = {"groups": json.loads(json.dumps(groups))}
    with contextlib.redirect_stderr(io.StringIO()): L.derive_done(r, td, NAME)
    return r
def reads(r):
    d = replan.dependency_graph(L.groups_of(r), {})[2]
    return {k[4:]: ("open" if L.is_open(v) else "done", "done" if k in d else "open") for k, v in L.groups_of(r).items()}
def reduced(groups, keep):
    """plan_audit's own route: read (derived), reduced, written, read again by replan."""
    return reads(derive(plan_audit.reduced_roster(derive(groups), {f"R13-{k}" for k in keep})["groups"]))
def show(t, v): print(f"{t:62} {v}")

print("## C1 (rule, planner)")
M = lambda to, t="x": f"{t} [moved: R13-{to}]"
show("ring of 2", reads(derive([grp("A", [M("B"), OWN]), grp("B", [M("A"), OWN])])))
show("self", reads(derive([grp("A", [M("A"), OWN])])))
show("ring of 3", reads(derive([grp("A", [M("B"), OWN]), grp("B", [M("C"), OWN]), grp("C", [M("A"), OWN])])))
show("chain into a ring A>B>C>B", reads(derive([grp("A", [M("B"), OWN]), grp("B", [M("C"), OWN]), grp("C", [M("B"), OWN])])))
show("chain A>B>C, C holds", reads(derive([grp("A", [M("B"), OWN]), grp("B", [M("C"), OWN]), grp("C", ["x"], "in-progress")])))
show("chain A>B>C, C dropped it", reads(derive([grp("A", [M("B"), OWN]), grp("B", [M("C"), OWN]), grp("C", ["y"], "in-progress")])))
show("ring with a way out (B also moved it to D, held)", reads(derive([grp("A", [M("B"), OWN]), grp("B", [M("A"), M("D"), OWN]), grp("D", ["x"], "in-progress")])))
def oracle(groups):
    """Independent: walk forwards from each moved carry over (group) nodes; settled iff some reached group has the text under another mark."""
    G, out = {x["group"]: x for x in groups}, {}
    for x in groups:
        ok = proven = True; proven = False
        for c in x["carry"]:
            body, _, m = c.partition(" ["); kind = m.split(":")[0]
            if kind == "implemented": proven = True
            elif kind == "": ok = False
            elif kind == "moved":
                todo, seen, hit = [m[7:-1].strip()], {x["group"]}, False
                while todo:
                    n = todo.pop()
                    if n in seen or n not in G: continue
                    seen.add(n)
                    for d in G[n]["carry"]:
                        b, _, k = d.partition(" [")
                        if b != body: continue
                        if k.startswith("moved"): todo.append(k[7:-1].strip())
                        else: hit = True
                ok = ok and hit
        out[x["group"][4:]] = "done" if ok and proven else "open"
    return out
L_touch = lambda repo, shas, ref=None: {s: ["a.py"] for s in shas}
def fuzz(seed):
    R = random.Random(seed); ids = "ABCDE"; out = []
    for n in ids:
        cs = [OWN] if R.random() < .9 else []
        for t in "xy":
            for _ in range(R.choice((0, 1, 1, 1, 2))):
                cs.append(R.choice((f"{t}t", M(R.choice(ids + "Z"), t + "t"), M(R.choice(ids), t + "t"), M(R.choice(ids), t + "t"), f"{t}t [dismissed: no]")))
        out.append(grp(n, cs, R.choice(("done", "done", "carries-open", "in-progress"))))
    return out, R
L._touched = L_touch; L.no_history = lambda *a, **k: ""; saved_git = L._git
L._git = lambda *a, **k: subprocess.CompletedProcess(a, 0, "", "")
bad = 0; missing = extra = 0; ex = {}
for s in range(N):
    gs, R = fuzz(s); d = derive(gs); r = reads(d); o = oracle(gs)
    for x in gs:
        n = x["group"][4:]
        if x["resume"]["stage"] == "done": bad += (r[n][0] != o[n])
    openers = [n for n in r if r[n][1] == "open"]
    drop = {n for n in openers if R.random() < .5}
    red = reduced(gs, set(r) - drop)
    for n in red:
        if red[n][1] != r[n][1]:
            k = "missing work reads done" if red[n][1] == "done" else "done reads open"
            missing += red[n][1] == "done"; extra += red[n][1] == "open"; ex.setdefault(k, (n, sorted(drop), {x["group"][4:]: (x["resume"]["stage"], x["carry"][:]) for x in gs}))
show(f"C1 fuzz, {N} rosters of 5: rule against an own walk, disagreements", bad)
print("## C2: planner verdict, whole against reduced (only open groups dropped)")
show("fuzz: open in whole, done in reduced (rosters x groups)", missing)
show("fuzz: done in whole, open in reduced", extra)
L._git = saved_git; L._touched = real_touched
import importlib; importlib.reload(L)
LIVE = lambda *c: grp("OUT", list(c), "in-progress")
for t, gs, keep in (
    ("carry moved to a group that never was", [grp("A", [M("NEVER"), OWN])], "A"),
    ("carries-open, answered, OUT holds x, dropped", [grp("A", [M("OUT"), OWN], "carries-open"), LIVE("x")], "A"),
    ("done, OUT lost x, dropped", [grp("A", [M("OUT"), OWN]), LIVE("y")], "A"),
    ("carries-open, OUT lost x, dropped", [grp("A", [M("OUT"), OWN], "carries-open"), LIVE("y")], "A"),
    ("ring A>OUT>A, OUT in progress, dropped", [grp("A", [M("OUT"), OWN]), LIVE(M("A"))], "A"),
    ("chain A>B>OUT, OUT holds x, dropped", [grp("A", [M("B"), OWN]), grp("B", [M("OUT"), OWN]), LIVE("x")], "AB")):
    show(t, f"whole {reads(derive(gs))['A']}  reduced {reduced(gs, keep)['A']}")

print("## item 2: mark-carry over a mark")
def op(groups, *argv, repo=td):
    r = {"groups": json.loads(json.dumps(groups))}
    try:
        a, value, rest = E.parse_op([*argv, "--worktree", td]); a.checkout = repo
        h, rl = E.hold_done, L.read_legacy; E.hold_done = lambda *x, **k: []; E.roster_lib.read_legacy = lambda *x, **k: {}
        try:
            with contextlib.redirect_stdout(io.StringIO()): E.make_edit(a, value, rest)(r, NAME)
        finally: E.hold_done = h; E.roster_lib.read_legacy = rl
        with contextlib.redirect_stderr(io.StringIO()): L.derive_done(r, repo, NAME)
    except E.Refuse as e: return "REFUSED " + str(e)[:90]
    except SystemExit: return "REFUSED by the parser"
    x = r["groups"][0]; names = {sha: "GOOD", lost: "LOST", other: "NEAR", sha[:9]: "GOOD9"}
    c = str(x["carry"]);
    for k, v in names.items(): c = c.replace(k, v)
    return x["resume"]["stage"], c
def one(mark, **kw): return [{**grp("A", [f"x [implemented: {mark}]"], "carries-open"), **kw}]
MK = ("mark-carry", "R13-A", "0")
show("proven, by another sha", op(one(sha), *MK, "implemented", other))
show("proven by a short sha, by the full one", op(one(sha[:9]), *MK, "implemented", sha))
show("lost, by the good sha", op(one(lost), *MK, "implemented", sha))
show("near, by the good sha", op(one(other), *MK, "implemented", sha))
show("near, by the lost sha (false for false)", op(one(other), *MK, "implemented", lost))
show("near, by the same sha", op(one(other), *MK, "implemented", other))
show("near, dismissed", op(one(other), *MK, "dismissed", "no"))
show("near, moved", op(one(other) + [grp("B", ["x"], "in-progress")], *MK, "moved", "R13-B"))
show("dismissed, by the good sha", op([grp("A", ["x [dismissed: no]"], "carries-open")], *MK, "implemented", sha))
show("proven, group has no files", op(one(sha, files=[]), *MK, "implemented", other))
show("proven until set-files moved the files, by a new one", op(one(sha, files=["other.py"]), *MK, "implemented", other))
sh = tempfile.mkdtemp(); subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{td}", sh], check=True, env=env)
show("proven, in a shallow clone, by another", op(one(sha), *MK, "implemented", other, repo=sh))
b = tempfile.mkdtemp(); subprocess.run(["git", "clone", "-q", "--no-local", td, b], check=True, env=env)
subprocess.run(["git", "-C", b, "unpack-objects", "-q"], stdin=subprocess.DEVNULL, env=env)
pk = list(Path(b, ".git/objects/pack").glob("*.pack"))
for p in pk:
    q = Path(b, p.name); p.rename(q); p.with_suffix(".idx").unlink(); q2 = open(q, "rb")
    subprocess.run(["git", "-C", b, "unpack-objects", "-q"], stdin=q2, check=True, env=env)
t = g("rev-parse", sha + "^{tree}"); f = Path(b, ".git/objects", t[:2], t[2:]); f.unlink()
show("proven, its tree is unreadable here, by another", op(one(sha), *MK, "implemented", other, repo=b))
```
