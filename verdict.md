Fix review: merge fd9bd9adc473c064d94bf005fe0c3822371d86c2
pending-ci: gate

Group R12-OWNER-BATCH-BUILDER, round 2, delta review of a0696d341c..fd9bd9adc4 (three files: the tool, its self-test, its instrument page). Both blocking findings of round 1 are resolved. The handoff ref was at this head when the review began and moved during it: see the note head-moved.
Instruments: round 1's own `ev/plant.py` and `ev/extra.py`, run at both heads, and three written for this round (planted cases, a leave-members-out replay of real batches, targeted mutants). They are the reviewer's, not a finder's, and by the brief they are described here and not published.

## The two blocking findings

1. False REVIEWED with a lane not listed: resolved as asked.
   - Round 1's planted case, lane not listed: at a0696d34 the hand resolution and the lane commit read `REVIEWED by probe/pre-lane-...`; here both read `NEEDS-REVIEW unless lane's verdict judged the join`, and an `UNLISTED lane` line names the head. Lane listed: the same lines at both heads.
   - Real history: batches B (joined head, and the lane head e7e0fafd), C, D1 and tools, 101 member lists in all: each member left out alone, none listed, and twelve random halves per batch. No commit reads REVIEWED by a verdict that is not its own item's (three of #4912's commits read as 4912's and were also reviewed as act-wrong-first, the same work). The verdict refs are today's; members are the merges on the first-parent line that carry a merge verdict.
   - `--join` with an item no verdict in the head carries refuses.
2. `plan` reading round 11's roster: resolved. The plain command prints the `ROSTER` line, refuses (exit 1) and names `--roster-ref origin/handoff/audit-r12-roster`; with that option it reads round 12's and plans 9 members, 51 left, against main 381da76e. The page says so.

Round 1's notes on superseded-head, batch-name and largest-set are also repaired: the planted head is `LEFT ... superseded by`, `owner-batch-builder` is a MEMBER, and `largest` now covers 4 where it covered 3.

## Notes

- Note: unlisted-lane-residue: the rule withholds a lane's verdict only from commits that stand on a listed member or on another item's merge-reviewed head. Planted, lane and head x both missing from the member list: a head x that a `blocked` verdict names reads `REVIEWED by probe/pre-lane-...`, and so does a hand resolution of two unreviewed heads. Not a block: it takes two omissions, `plan` and `build` refuse such an x, the same run prints NEEDS-REVIEW and `UNLISTED` for the lane, and none of the 101 real lists shows it. The tool holds the `blocked` verdict and could refuse on it.
Carry: R12-CLASS-CLOSE-GOV
- Note: silent-first-repair: with a complete member list, a repair commit made on the base before the first member is printed on no line when a listed lane was cut from the batch; after the first member it reads NEEDS-REVIEW. The same at a0696d34, so it is older than this delta and round 1 did not name it. Batch C opens with such a commit (fed480df), though no listed lane there hides it. The body's sentence that `check` lists what a lane carries does not hold for it. Until repaired, a seat reads `git log --first-parent <base>..<head>` beside `check`.
Carry: R12-CLASS-CLOSE-GOV
- Note: stale-body: the body at d0364367 names head a0696d34, 110 checks and the old mutant count, and its `check` commands and table predate `--join` and the refusal of a head main holds. It needs this head and its figures before the pull request.
Carry: dismissed: paperwork the pull request body settles
- Note: head-moved: the handoff ref went to 3bd8e73bb397f716423b4897add627b6a36260e9 during this review: a merge of main 381da76e and a commit that takes main's `tests/structure_budgets.json`. This verdict is on fd9bd9ad only. `review_carry.py` answers FRESH-REVIEW for the new head, because of that one file. The other eight files of the group's diff, the tool, its self-test and its page among them, are the same blobs at both heads, so the self-test, mutant and planted results stand for them; the new head's own diff no longer holds the budget row. What it still owes is the read of that one file. `ci_predict.py` called the old head unmergeable into main, though `git merge-tree` with this repository's drivers exits 0; the merge settles that either way.
Carry: dismissed: the new head needs its own dispatch, nothing in the tool is open

## What was run

- `batch_build.py --self-test`: 141 checks, 0 failed.
- 14 targeted mutants on the delta's lines (the four conditions of `readers`, the UNLISTED record, the `--join` and `--main` refusals, both roster refusals, the ROSTER line, `successor`, `is_batch`, `largest`): 14 killed, each by a check that names the behaviour. The fixer's own mutant count was not re-derived.
- `selftest_wiring.py --check`: 178 wired, 0 unwired, 0 index gaps. `tests/structure.py` and `tests/doc_claims.py` exit 0.
- VERSION, manifest, notes and claim files are untouched by the delta.
- Not run: the gate, the mutation table, any job of the box plan. The red history was not read here, and there is no pull request whose checks could be read.

RESULT unlisted_lane_false_reviewed=0 commits in 101 real member lists (round 1: 13 in one)
RESULT default_plan=refused with the round-12 ref named; 9 members with it
RESULT planted_residue=2 shapes, both with the UNLISTED line
