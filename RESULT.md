Fix review: blocked bbe40a7bbfb51c5a591c9e15e721a1dcadf531db class-open: roster_lib.done_why on two groups that move one text to each other; plan_audit.reduced_roster; prune_refs.done_group_branches and record-commit without a test

# Review of r13-derived-done, round 2 (the delta cbb8ba2064 to bbe40a7bbf)

B1 to B4 and note 6 are answered. B5 is answered for the six rows it named; the new code brings new untested conditions. Three small things block. A trial patch for C1 and C2 is at the end: 13 lines added and 4 removed, plus one fixture line.
The brief gave no bus nonce. Every harness here is the reviewer's own. As settled in the brief, a dismissed or moved carry counts beside an implemented one; that is pending the owner's word and I did not judge it.

## Blocking

### C1. Two groups that move one text to each other both read done
Shown with the operations alone. A and B are in progress. Both hold the text `x` and each has an implemented carry of its own.

1. `mark-carry A 0 moved B`: accepted.
2. `mark-carry B 0 moved A`: accepted.
3. Both groups are set done.

The rule and the planner read both as done, and nobody holds `x`. A carry marked by hand as moved to its own group does the same (`mark-carry` refuses that one).
The way out is simple, so it blocks as the brief asks: a text the destination has itself moved on counts only if the next group holds it, and a ring holds nothing. With the patch both groups read open, a real chain A to B to C still reads done, `roster_lib --self-test` passes (172, 0 failed), and the live roster read as round 13 gives the same 7 done groups.
The self-test needs a case for the ring and one for the chain.
Carry: dismissed: to be fixed in this change before merge

### C2. `plan_audit.reduced_roster` changes the answer in both directions
It drops a moved carry only from groups whose stored stage is done, and drops it whenever the destination is outside `keep`, also when no such group exists. (rule, planner):

| group | whole roster | reduced, at cbb8ba2064 | reduced, at head | with the patch |
|---|---|---|---|---|
| done, carry moved to a group that never existed | open, open | open, done | **done, done** | open, open |
| carries-open, every carry answered, destination dropped | open, done | open, done | **open, open** | open, done |

The first row is missing work read as done. The second is new in this delta: a finished group goes back into the floor as open work. Both reach the plan audit's projection B, whose input `floor` is written from this function. I drove the function and the planner's graph, not a whole objective check.
The self-test at head pins the first row: its destination `OUT` is in no roster. With `OUT` added to the fixture, the patched file passes (116, 0 failed).
Carry: dismissed: to be fixed in this change before merge

### C3. New conditions that no self-test holds
I removed 16 conditions, one at a time, and ran the self-test of the changed file, plus roster_lib's where the reader test lives there. 8 were killed and 8 survived.

| survivor | what it means | needs a test |
|---|---|---|
| `prune_refs.done_group_branches` reads raw | this list decides **which branches are deleted**. Raw, it returns the branch of an unproven done group; at head it returns none. The test drives only `open_group_ids` | yes |
| `prune_refs.main` reads raw | feeds `named_refs` in the same tool | yes, with the row above |
| `record-commit` without its sha test | the check says "and no sha", but the group already has an implemented carry, so another refusal answers. Without the test, `record-commit G main` would be written | yes |
| missing `origin/main` in `no_history` | the write refuses such a clone and the page promises it; only the shallow half is tested | yes |
| `carry_base_recheck` reads raw | the report says so itself | no |
| `close-group` without the other groups | a moved carry then reads open: the safe side | no |
| fallback to the tool's own clone | a copy outside a clone would read open: the safe side | no |
| stale reason not cleared | no file holds the key | no |

Killed: shallow test, `off_main` where nobody can say, moved text compared with its mark, unmarked carry, reason on a held group, first carry settles all, touch test, reduced roster keeps moved carries.
Carry: dismissed: to be fixed in this change before merge

## 1. The first review's items, by my own harness

| item | at cbb8ba2064 | at head | answered |
|---|---|---|---|
| B1 planner beside the rule | no carry, dismissed, moved and lost sha: planner done | all four open in both; proven done in both | yes |
| B2 closeout, 4 open groups | names 1 | names 4 | yes |
| B2 other raw readers | several | see section 2 | yes |
| B3 no carry | no way by one operation | `record-commit`: done | yes |
| B3 sha not on main | refused | `mark-carry` again: done, old mark kept | yes |
| B4 speed | 47 to 48 s, 1585 git calls (first review's figures, not re-measured) | 0.71 to 0.88 s, 8 calls | yes |
| B5 six rows | not held | I spot-checked two (shallow, held group): red. The builder's run covers the rest; I did not repeat it | yes |
| 6 shallow clone says so, touch limit written down | silent | one line on stderr; the page states the limit | yes |

## 2. The new readers and `record-commit`

**Readers.** I had every non-test file under tools, tests and the workflows searched for code that parses a roster itself and uses a stage. What is left raw:
- `flow_metrics` and `merge_throughput` read history, accepted in round 1. `roster_queue show` prints the stored word.
- `check_scopes` asks only whether a group can take a carry, and done and carries-open both cannot.
- `check-wave-script.mjs` checks the vocabulary. `doc_claims` reads only round 10 marks.
- `roster_sync` and `roster_edit` write through `write_roster`, which derives.

None of these makes missing work read done. The search was a text search with a reading of each hit; `scorecard.py`'s source of groups was not traced.

**`record-commit`** lost nothing in 9 shapes: no carry, dismissed only, a pending carry beside it (stays open), stage done in the file, in progress (stays so), no `resume.commit`, sha not on main (stays open), the wrong commit, and a second call (refused). It proves only what the rule proves: any commit on main that touches one of the files is accepted.

Note: harness: a mark whose sha is on main but touches none of the files has no repair. `mark-carry` refuses (already marked) and so does `record-commit`. For the group's own commit, `drop-carry` and `record-commit` again works and loses nothing. For a real carry, the drop loses its text and `append-carry` is refused on a carries-open group. Letting `mark-carry` replace any implemented mark that does not prove its group would close this; the page should name the case.
Carry: dismissed: small addition to this same change

Note: harness: a carry moved to a group that is later refused or deferred still counts, though nobody will do it.
Carry: dismissed: part of the moved rule that is pending the owner's word

Note: harness: a short text matches inside a longer word: `x` is found in "fix the axle". The operations write whole sentences, so this is unlikely.
Carry: dismissed: accepted as a stated limit

Note: harness: a round 13 roster copied under another name, with more R12 ids than R13 ids, is read as written, so a false done is believed. Under its own name it is judged. The live round 12 roster has 233 of 234 ids of its own round, so this needs an unusual roster.
Carry: dismissed: accepted as a stated limit of copies

## 3. The limit named in the brief
Shown, and blocked as C1.

## 4. Conditions taken away
C3. Eight of sixteen turned a self-test red, more than the six asked for, but four of the survivors matter.

## 5. Old rosters and time
Rosters up to round 12 read exactly as written, the same at cbb8ba2064 and at head: 23 files (those in the tree and rounds 9 to 12 of the live branch), each under its own name and as a copy, and by `show_roster` at main and at the live branch.

Live roster at 8a2e2b317b, 234 groups, 156 stored as done, a fresh process each time:

| roster | clone | cold | warm | git calls | read done |
|---|---|---|---|---|---|
| as round 12 | full | 0.01 s | 0.00 s | 0 | 156 |
| as round 12 | shallow | 0.00 s | 0.00 to 0.01 s | 0 | 156 |
| as round 13 | full | 0.74 s | 0.62, 0.63 s | 8 | 7 |
| as round 13 | shallow | 0.04 s | 0.02 s | 5 | 0, with one line on stderr |
| finished (synthetic) | full | 0.88 s | 0.71, 0.76 s | 8 | 10 |
| finished (synthetic) | shallow | 0.03 s | 0.02 s | 5 | 0, with one line |

The finished roster is the live one with every carry of a done group marked by a random first-parent commit, so most read open; the git work is the same.

## Checks at head
`roster_lib` 172 and `plan_audit` 116, 0 failed. `tests/structure.py` and `policy_lint.mjs` exit 0. The branch merges into main without a conflict. No version, notes, budget, claim or production file is in the diff.
Not run: the gate, prepr.sh, and the lint with `--pr-body`, so no red history was read. `brief_lint.mjs` was not driven by me.

## Trial patch for C1 and C2
```diff
diff --git a/tools/audit/seat/plan_audit.py b/tools/audit/seat/plan_audit.py
index 950a7fa388..d553c67b54 100644
--- a/tools/audit/seat/plan_audit.py
+++ b/tools/audit/seat/plan_audit.py
@@ -522,11 +522,13 @@ def kept_in_floor(block: dict, projected: dict) -> set[str]:
 def reduced_roster(roster: dict, keep: set[str]) -> dict:
     """`roster` less the groups outside `keep`. A done group's carry moved to one of
     those goes too: with its destination gone it would read the group open."""
+    known = roster_lib.groups_of(roster)
+
     def kept(g: dict) -> dict:
-        if (g.get("resume") or {}).get("stage") not in roster_lib.DONE_STAGES or not g.get("carry"):
+        if (g.get("resume") or {}).get("stage") not in roster_lib.DONE_STAGES + ("carries-open",) or not g.get("carry"):
             return g
         marks = [(c, roster_lib.carry_mark(c) or ("", "")) for c in g["carry"]]
-        return {**g, "carry": [c for c, (kind, to) in marks if kind != "moved" or to in keep]}
+        return {**g, "carry": [c for c, (kind, to) in marks if kind != "moved" or to in keep or to not in known]}
     return {**roster, "groups": [kept(g) for g in roster.get("groups") or [] if g.get("group") in keep]}
 
 
@@ -1321,7 +1323,7 @@ def self_test() -> int:
       [g["group"] for g in reduced_roster(roster, {"G1", "OLD"})["groups"]] == ["G1", "OLD"]
       and reduced_roster(roster, set())["cutover"] == 1)
     with_moves = {"groups": [{"group": "G", "resume": {"stage": s}, "carry": ["a [moved: G2]", "b [moved: OUT]", "c"]}
-                             for s in ("done", "in-progress")]}
+                             for s in ("done", "in-progress")] + [{"group": "OUT"}]}
     t("the reduced roster drops a done group's carry moved to a dropped group, and no other",
       [g["carry"] for g in reduced_roster(with_moves, {"G", "G2"})["groups"]]
       == [["a [moved: G2]", "c"], ["a [moved: G2]", "b [moved: OUT]", "c"]])
diff --git a/tools/audit/seat/roster_lib.py b/tools/audit/seat/roster_lib.py
index 0c28194df0..9471ec94ed 100644
--- a/tools/audit/seat/roster_lib.py
+++ b/tools/audit/seat/roster_lib.py
@@ -392,6 +392,14 @@ def _implemented(groups) -> set:
     return {sha for kind, sha in marks if kind == "implemented" and SHA_RE.match(sha)}
 
 
+def _held(text: str, gid: str, groups: dict, seen: set) -> bool:
+    """Whether `gid` holds `text`, or passed it on to a group that does; a ring holds nothing."""
+    if gid in seen:
+        return False
+    marks = [carry_mark(d) or ("", "") for d in (groups.get(gid) or {}).get("carry") or [] if text in str(d)]
+    return any(kind != "moved" or _held(text, to, groups, seen | {gid}) for kind, to in marks)
+
+
 def done_why(group: dict, repo: str, ref: str = MAIN_REF, groups: "dict | None" = None,
              touched: "dict | None" = None) -> "str | None":
     """Why `group` does not read done, or None when it does: the one rule.
@@ -411,8 +419,7 @@ def done_why(group: dict, repo: str, ref: str = MAIN_REF, groups: "dict | None"
                 return f"carry {i}: {arg} touches none of the group's files"
             proven = True
         elif kind == "moved":
-            if not any(carry_text(c) in str(d)
-                       for d in ((groups or {}).get(arg) or {}).get("carry") or []):
+            if not _held(carry_text(c), arg, groups or {}, {group.get("group")}):
                 return f"carry {i} is moved, and {arg} does not hold its text"
         elif not arg.strip():
             return f"carry {i} is {kind}"
```

## Harness (argument: the checkout to drive)

```python
"""Reviewer's own harness: B1-B3 at a given checkout, then the attacks on the new readers and operations.
Argument: the checkout whose tools are driven. Every roster lives in a scratch repository."""
import contextlib, io, json, os, subprocess, sys, tempfile
from pathlib import Path
TREE = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(TREE / "tools/audit/seat"), str(TREE / "tools/plan"), str(TREE / "tools/audit")]
import closeout, plan_audit, replan, roster_edit, roster_lib as L
env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
td = tempfile.mkdtemp()


def g(*a):
    return subprocess.run(["git", "-C", td, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                          capture_output=True, text=True, check=True, env=env).stdout.strip()


def commit(name):
    (Path(td) / name).write_text(name); g("add", name); g("commit", "-qm", name); return g("rev-parse", "HEAD")


g("init", "-q", "-b", "main"); commit("base")
sha = commit("a.py"); other = commit("other.py")
g("checkout", "-qb", "recut", sha); (Path(td) / "a.py").write_text("again"); g("commit", "-qam", "lost"); lost = g("rev-parse", "HEAD")
g("checkout", "-q", "main"); g("update-ref", "refs/remotes/origin/main", "main")
IMPL, LOST, NEAR = (f"[implemented: {s}]" for s in (sha, lost, other))


def grp(n, carry, stage="done", **kw):
    return {"group": f"R13-{n}", "brief": "b", "size": "S", "files": ["a.py"], "carry": carry, "issues": [], "after": [],
            "resume": {"stage": stage, "commit": sha, "pr": 1, "branch": "b"}, **kw}


def derive(groups, name="wave-r13-groups.json"):
    r = {"groups": json.loads(json.dumps(groups))}
    with contextlib.redirect_stderr(io.StringIO()):
        L.derive_done(r, td, name)
    return r


def reads(groups, name="wave-r13-groups.json"):
    r = derive(groups, name)
    d = replan.dependency_graph(L.groups_of(r), {})[2]
    return {k[4:]: ("done" if not L.is_open(v) else "open", "done" if k in d else "open") for k, v in L.groups_of(r).items()}


def show(title, rows):
    print(f"\n## {title}")
    for k, v in rows.items():
        print(f"  {k:28} {v}")


show("B1: (rule, planner)", reads([grp("NOCARRY", []), grp("DISMISSED", ["x [dismissed: no]"]), grp("MOVED", ["x [moved: R13-LIVE]"]),
     grp("LOST", ["x " + LOST]), grp("UNMARKED", ["x"]), grp("PROVEN", ["x " + IMPL]), grp("LIVE", ["x"], "in-progress")]))

d = Path(td) / "r"; d.mkdir()
p = d / "wave-r13-groups.json"
six = [grp("NOCARRY", []), grp("LOST", ["x " + LOST]), grp("UNMARKED", ["x"]), grp("PROVEN", ["x " + IMPL]), grp("LIVE", ["x"], "in-progress")]
p.write_text(json.dumps({"groups": six}))
g("add", "r"); g("commit", "-qm", "roster"); g("update-ref", "refs/remotes/origin/main", "main")
seen = []
held, closeout.run = closeout.run, lambda c, apply: seen.extend(closeout.roster_blockers(c.roster, c.self_group)) or 0
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    closeout.main(["--roster-file", str(p), "--orch-root", td])
closeout.run = held
show("B2: closeout.main names as blockers (4 expected)", {"blockers": sorted(seen)})


def op(groups, *argv, off=True):
    """The op on `groups` as the editor's callback runs it, then the write path's derive."""
    r = {"groups": json.loads(json.dumps(groups))}
    try:
        a, value, rest = roster_edit.parse_op([*argv, "--worktree", td])
        a.checkout = td
        held, roster_lib_read = roster_edit.hold_done, L.read_legacy
        roster_edit.hold_done, L.read_legacy = (lambda *x, **k: []), (lambda *x, **k: {})
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                roster_edit.make_edit(a, value, rest)(r, "wave-r13-groups.json")
        finally:
            roster_edit.hold_done, L.read_legacy = held, roster_lib_read
        L.derive_done(r, td, "wave-r13-groups.json")
    except roster_edit.Refuse as e:
        return r["groups"], f"REFUSED {str(e)[:110]}"
    except SystemExit:
        return r["groups"], "REFUSED by the parser"
    for x in r["groups"]:
        x.pop("unproven", None)
    return r["groups"], r["groups"][0]["resume"]["stage"]


rows = {}
rows["no carry, record-commit"] = op([grp("A", [], "carries-open")], "record-commit", "R13-A", sha)[1]
rows["lost sha, mark-carry again"] = op([grp("A", ["x " + LOST], "carries-open")], "mark-carry", "R13-A", "0", "implemented", sha)[1]
near = [grp("A", ["x " + NEAR], "carries-open")]
rows["on main, touches none: mark"] = op(near, "mark-carry", "R13-A", "0", "implemented", sha)[1]
rows["on main, touches none: record"] = op(near, "record-commit", "R13-A", sha)[1]
wrong, rows["record-commit, a wrong commit"] = op([grp("A", [], "carries-open")], "record-commit", "R13-A", other)
rows["  then the right commit"] = op(wrong, "record-commit", "R13-A", sha)[1]
rows["  then mark-carry"] = op(wrong, "mark-carry", "R13-A", "--match", "own commit", "implemented", sha)[1]
dropped, rows["  then drop-carry"] = op(wrong, "drop-carry", "R13-A", "--match", "own commit")
rows["  and record-commit"] = op(dropped, "record-commit", "R13-A", sha)[1]
rows["no carry, record-commit off main"] = op([grp("A", [], "carries-open")], "record-commit", "R13-A", lost)[1]
rows["pending carry beside record"] = op([grp("A", ["x"], "carries-open")], "record-commit", "R13-A", sha)[1]
rows["dismissed only, record"] = op([grp("A", ["x [dismissed: no]"], "carries-open")], "record-commit", "R13-A", sha)[1]
rows["stage done in the file, record"] = op([grp("A", [])], "record-commit", "R13-A", sha)[1]
rows["in progress, record"] = op([grp("A", [], "in-progress")], "record-commit", "R13-A", sha)[1]
nocommit = grp("A", [], "carries-open"); nocommit["resume"]["commit"] = None
rows["no resume.commit, record"] = op([nocommit], "record-commit", "R13-A", sha)[1]
show("B3 and record-commit (stage written)", rows)

a, b = grp("A", ["x", "own " + IMPL], "in-progress"), grp("B", ["x", "own " + IMPL], "in-progress")
two, r1 = op([a, b], "mark-carry", "R13-A", "0", "moved", "R13-B")
two, r2 = op(two, "mark-carry", "R13-B", "0", "moved", "R13-A")
for x in two:
    x["resume"]["stage"] = "done"
show("two groups that move one text to each other, by the ops alone", {"ops": (r1, r2), **reads(two)})
rows = {}
rows.update(reads([grp("SELF", ["x [moved: R13-SELF]", "own " + IMPL])]))
rows.update({k: v for k, v in reads([grp("CHAIN1", ["x [moved: R13-CHAIN2]", IMPL.join(["o ", ""])]), grp("CHAIN2", ["x [moved: R13-END]", "o " + IMPL]),
             grp("END", ["x"], "in-progress")]).items()})
rows.update(reads([grp("TO-REFUSED", ["x [moved: R13-NO]", "o " + IMPL]), grp("NO", ["x"], "refused")]))
rows.update(reads([grp("SHORT", ["x [moved: R13-W]", "o " + IMPL]), grp("W", ["fix the axle"], "in-progress")]))
show("moved: other shapes (rule, planner)", rows)

rows = {}
src = [grp("G", ["x [moved: R13-NEVER-WAS]", "o " + IMPL]), grp("H", ["x [moved: R13-D]", "o " + IMPL], "carries-open"),
       grp("D", ["x"], "in-progress"), grp("L", ["y"], "in-progress")]
if hasattr(plan_audit, "reduced_roster"):
    for label, r in (("whole", src), ("reduced", plan_audit.reduced_roster({"groups": src}, {"R13-G", "R13-H", "R13-L"})["groups"])):
        rows[label] = reads(r)
show("plan_audit's reduced roster, D dropped", rows)

mostly12 = [grp("X", [])] + [dict(grp(f"C{i}", ["x"], "in-progress"), group=f"R12-C{i}") for i in range(3)]
show("a round 13 roster holding more R12 ids", {"own name": reads(mostly12)["X"], "copy": reads(mostly12, "copy.json")["X"]})
```
