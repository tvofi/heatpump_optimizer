Fix review: merge 3e6bf8bd32448f9fac8da883d89993e0f6390f67

# Review of r13-derived-done, round 4 (the delta 7bd0663738 to 3e6bf8bd32)

C2 is answered. The P2 mutant harness aborts at main as well, so this branch did not break it. The join with main d04c3bef18 is clean and prepr.sh passes on it, scoped.
Two notes, neither blocks. This is the fourth round, the one from which `fix-review.md` owes a re-cut; with nothing left open I see nothing to re-cut.
No bus nonce was given. The harnesses below are the reviewer's own, not a finder's.

## 1. C2 with other seeds
20000 rosters of four to seven groups, seeds 50000 to 69999. Every text moves at least twice along a chain, some chains close into a ring, some carries bear two marks, and one text is part of another. "Floor" takes the groups to keep from `kept_in_floor`; "random" drops half of the open ones.

| planner's or rule's answer, reduced against whole | 7bd0663738, random | 7bd0663738, floor | head, random | head, floor |
|---|---|---|---|---|
| groups compared | 62895 | 47547 | 62895 | 47547 |
| open in the whole, done in the reduced | 4532 | 3660 | 0 | 0 |
| done in the whole, open in the reduced | 5343 | 5489 | 0 | 0 |
| the rule's own answer differs | 3564 | 3626 | 0 | 0 |
| open groups whose dependencies differ | 0 | 1249 | 0 | 0 |
| rosters replan refuses for an edge to no group | not a measure | 987 | not a measure | 0 |

In the random arm an edge to a dropped group is the harness's own doing, so its refusals say nothing; those edges are removed and the answers compared.
Null control: the same rosters under a round 12 name, where done is read as written: 0 differences at both ends.
The reason it holds: only carries that the whole roster holds are dropped, those prove nothing, and dropping carries cannot make an unheld one held.

**Mutants of the delta**, against `plan_audit.py --self-test` (unchanged: rc 0, 0 FAIL):

| removed or changed | FAIL lines |
|---|---|
| the held condition (every moved carry dropped), the one the report names | 4 |
| nothing dropped | 3 |
| marks left on the text looked up | 3 |
| destinations looked up among the kept groups only | 3 |
| `carries-open` groups not reduced | 2 |
| groups still open reduced too | 1 |
| the test for `moved` | 0; no answer changes in 4000 fuzzed rosters, the destination of any other mark names no group |
| the group itself as already seen (`{g["group"]}` to `set()`) | 0; see the note |

Note: tests: the last row is a real condition that no check pins. Without it, a group that moved a text into a ring and also holds that text under another mark reads done in the reduced roster and open in the whole: 109 (random) and 89 (floor) groups in 4000 rosters. The code at head is right. This row, put before "a chain A to B to OUT", is green at head and gives 1 FAIL line without the condition:
```python
            ("a ring whose first group also holds the text", ("open", "open"), {"A"},
             [rows_group("A", "done", rows_move("OUT"), "x [dismissed: not needed]", own), rows_out(rows_move("A"))]),
```
Carry: dismissed: the code is right and the shape needs one text twice in a group; the row above is ready for whoever next opens the file

## 2. `r10_outside_intake_p2_mutants.py`
Main d04c3bef18 ends the same way: rc 2, "abort: mark-close-no-hold: ... occurs 0 times in tools/audit/seat/roster_edit.py". Both ends run the same 22 plants before it with the same verdicts (21 killed, the null control clean).
I counted every plant's anchor at main, 7bd0663738, head and the join: `mark-close-no-hold` is the only one not found once, in all four. The line it looks for now begins `if hold and (closed or`.
The abort hides nothing here. `mark-legacy-dropped`, the only plant after it, is killed when run by name at main and at head. `mark-close-no-hold` with the anchor `if hold and (closed or a.op == "set-stage"` and the replacement `if hold and (a.op == "set-stage"` is killed at head, 1 FAIL line.

Note: harness: the anchor is stale on main, older than this change; the repair above is tested.
Carry: dismissed: not of this change; both plants it hides were run here and are killed

## 3. Joined with main d04c3bef18
- `git merge-tree` and the merge: no conflict.
- `prepr.sh`, scoped, once, on the join: rc 0, no refusal. Its log says the code steps were skipped (`PREPR_SKIP_CODE=1`) and the closures step too. Merged structure and ci predict are ok; claim files are byte-identical to main. No body was passed, so the body step was skipped.
- rc 0 on the join: `tests/structure.py`, `policy_lint.mjs`, the same with `--budgets`, `brief_lint.mjs`, and the self-tests of roster_lib, plan_audit, prune_refs, roster_edit, postmerge, closeout, loop_ledger, round_metrics, sweep_gantt, orchestrator_tick, replan, group_costs, and beat_jobs (with `--no-mutants`).

The one phrase added to `instruments/roster_edit.py.md` states both cases for `mark-carry` and agrees with `mark_unproven`.

Not run: the gate, the lint with `--pr-body` (red history not read here), `carry_audit.py check`, the 113 plants of `r10_roster_ops_mutants.py`, and beat_jobs' own mutants.

## Harness for section 1 (arguments: the checkout, the first seed, the number of rosters)
```python
"""Round 4 reviewer harness. Args: checkout, first seed, count. Reduced roster vs whole, over rosters whose carries move twice
(a chain of two or more hops, and one text with two marks), real kept_in_floor, and after edges."""
import contextlib, copy, io, random, subprocess, sys
from pathlib import Path
T = Path(sys.argv[1]).resolve(); A, N = int(sys.argv[2]), int(sys.argv[3])
sys.path[:0] = [str(T / p) for p in ("tools/audit/seat", "tools/plan", "tools/audit")]
import plan_audit as P, replan, roster_lib as L
assert str(T) in L.__file__ and str(T) in P.__file__ and str(T) in replan.__file__
GOOD, NEAR, LOST = "a" * 40, "b" * 40, "c" * 40
L._touched = lambda repo, shas, ref=None: {s: {GOOD: ["a.py"], NEAR: ["z.py"]}.get(s, "not on main") for s in shas}
L.no_history = lambda *a, **k: ""
L._git = lambda *a, **k: subprocess.CompletedProcess(a, 0, "", "")
NAME = "wave-r13-groups.json"
def derive(r, name=NAME):
    r = copy.deepcopy(r)
    with contextlib.redirect_stderr(io.StringIO()): L.derive_done(r, ".", name)
    return r
def plan(r):
    G = L.groups_of(r); deps, _, done = replan.dependency_graph(G, {})
    return {n: ("open" if L.is_open(g) else "done", "done" if n in done else "open") for n, g in G.items()}, deps, done
def fuzz(R):
    ids = [f"R13-{c}" for c in "ABCDEFG"[:R.randint(4, 7)]]; gs = {}
    for n in ids:
        cs = [f"own {n} [implemented: {R.choice((GOOD,) * 12 + (NEAR, LOST))}]"] if R.random() < .92 else []
        gs[n] = {"group": n, "files": ["a.py"], "carry": cs, "after": [], "resume": {
            "stage": R.choice(("done", "done", "carries-open", "in-progress", "not-started")), "commit": GOOD}}
    for t in ("x", "x more", "y"):          # "x" is a substring of "x more"
        path = R.sample(ids, R.randint(3, len(ids)))
        if R.random() < .3: path.append(R.choice(path))          # a ring
        for a, b in zip(path, path[1:]):                          # at least two moves
            old = f" [moved: {R.choice(ids)}]" if R.random() < .3 else ""   # two marks on one text
            gs[a]["carry"].insert(R.randint(0, len(gs[a]["carry"])), f"{t}{old} [moved: {b}]")
        if path.count(path[-1]) == 1 and R.random() < .75:
            gs[path[-1]]["carry"].append(R.choice((t, t, f"{t} [implemented: {GOOD}]", f"{t} [dismissed: not needed]")))
    for i, n in enumerate(ids):
        gs[n]["after"] = [m for m in ids[:i] if R.random() < .2]
    lst = list(gs.values()); R.shuffle(lst)
    return {"groups": lst}
def run(mode, name=NAME):
    c = dict(rosters=0, dropped=0, compared=0, missing=0, extra=0, rule=0, edges=0, refused=0, twice=0, done_whole=0); ex = None
    for s in range(A, A + N):
        R = random.Random(f"r4-{mode}-{s}"); w = derive(fuzz(R), name); v, deps, done = plan(w)
        if mode == "floor":
            proj = {n: {"done": n in done, "after": deps.get(n, [])} for n in v}
            keep = P.kept_in_floor({"groups": {n: {"rank": R.choice((1, 2, 2, 2))} for n in v}}, proj)
        else: keep = {n for n in v if v[n][1] == "done" or R.random() < .5}
        c["rosters"] += 1; c["dropped"] += len(v) - len(keep); before = copy.deepcopy(w)
        red = P.reduced_roster(w, keep); assert w == before, "input mutated"
        G = L.groups_of(w)
        try: r2, deps2, _ = plan(derive(red, name))
        except replan.PlanError:
            c["refused"] += 1
            if mode == "floor": ex = ex or ("refused", s)
            for g in red["groups"]: g["after"] = [a for a in g["after"] if a in keep]
            r2, deps2, _ = plan(derive(red, name))
        for n in keep:
            c["compared"] += 1; c["done_whole"] += v[n][1] == "done"
            c["missing"] += (v[n][1], r2[n][1]) == ("open", "done"); c["extra"] += (v[n][1], r2[n][1]) == ("done", "open")
            c["rule"] += v[n][0] != r2[n][0]
            if mode == "floor" and v[n][1] == r2[n][1] == "open": c["edges"] += sorted(deps[n]) != sorted(deps2[n])
            for t in G[n]["carry"]:
                m = L.carry_mark(t)
                if m and m[0] == "moved" and any(L.carry_text(d) == L.carry_text(t) and (L.carry_mark(d) or ("",))[0] == "moved" for d in (G.get(m[1]) or {}).get("carry", [])): c["twice"] += 1; break
            if v[n] != r2[n] and ex is None: ex = (s, n, v[n], r2[n], sorted(set(v) - keep))
    print(mode, name, c, "example", ex)
run("random"); run("floor"); run("random", "wave-r12-groups.json")
```
