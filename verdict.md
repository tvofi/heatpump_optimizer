Fix review: blocked a0696d341ccd6dae9575012a23a762b24d7eeb49 false-reviewed: check prints REVIEWED for unreviewed hand resolutions when a lane cut from the batch is not listed as a member
pending-ci: gate

Group R12-OWNER-BATCH-BUILDER, first round, handoff review; merge base 638ef80fdb1f (origin/main), the tip of the handoff ref is this head and it merges cleanly.
The instruments in ev/ are the reviewer's own (REPO, WT, HOME are read from the environment). No finder harness exists: the group is an owner order with no finding.

## Blocking

### 1. `check` says REVIEWED for commits no verdict judged
`batch_build.py` `check()`: `inside` is every own commit that is not a listed member, and any merge verdict on one of them covers all it contains.
The tool's own rule, stated in the comment above it and in the body, is that the verdict of a lane cut from the batch judged the lane's change and not the batch's merges.
That rule holds only when the caller listed the lane. Left out of `--member`, the lane's verdict clears every hand resolution beneath it, silently and with exit 0.
- Planted (`ev/plant.py`, last two cases): a hand resolution of members a and b, then a reviewed lane on top. Lane listed: `NEEDS-REVIEW unless lane's verdict judged it`. Lane not listed: `REVIEWED by probe/pre-lane-...`.
- Real history (`ev/lane_unlisted_batch_b.txt`): batch B at e7e0fafda0ed (scope-relief, one config commit), its verdict refs as they stood before the review of the joined head.
  With the other seven members listed, 13 commits read `REVIEWED by probe/pre-scope-relief-e7e0fafd-local`, six of them hand resolutions (coordinator.py, store.py, services.py among the files). With scope-relief listed too, 12 lines read NEEDS-REVIEW.
Batches do carry reviewed heads that their member list omits (#4896, #4899, #4915), so an incomplete list is ordinary input. This is the line a reader uses to decide what still owes a review.
Wanted: a verdict clears own commits that stand on a listed member only if it is a verdict on the join; otherwise NEEDS-REVIEW, or a line naming the reviewed head that is not listed. With a check for the unlisted lane.
Carry: R12-OWNER-BATCH-BUILDER

### 2. `plan` as documented reads round 11's roster, so it reads no `after` edge of this round
With no `--roster-ref`, `roster_lib.reader_ref` takes the round from origin/main, whose newest roster is round 11's. Fetching the round-12 roster ref first changes nothing: the members printed are the same with and without it.
- Default (`ev/plan_default_roster.txt`): 14 members, 43 left; every candidate `no roster group found`; gov-metrics is a MEMBER.
- With `--roster-ref origin/handoff/audit-r12-roster` (`ev/plan_r12_roster.txt`): 12 members, 45 left; gov-metrics waits for R12-GOV-selftest-policy (in progress), and #4804 collides with text-tools-stable and is out.
So the plain command proposes a member the brief says must wait, at exit 0. The one warning printed speaks of an unmerged roster, not of a missing round. The instrument page names neither the option nor the need.
The resolver belongs to roster_lib and is not to be copied here. Wanted: `plan` prints the roster ref it read, and refuses or requires `--roster-ref` when no candidate matches a group in it.
Carry: R12-OWNER-BATCH-BUILDER

## Notes

- Note: superseded-head: `discover` keys the newest verdict by the ref's item name. Planted: a head merged under `probe/pre-zz-...` stays a MEMBER after its successor, recorded as the group's `resume.commit`, is blocked under `verdict/77`. No live member was in that state today. The roster it already reads would settle it.
Carry: R12-OWNER-BATCH-BUILDER
- Note: batch-name: `BATCH_REF` takes any handoff, handoff-wip or fix branch with "batch" in its name for a batch. A head on `handoff/owner-batch-builder`, this group's own, is `LEFT ... in batch handoff/owner-batch-builder`. Visible, and `--batch-ref` avoids it.
Carry: R12-OWNER-BATCH-BUILDER
- Note: largest-set: `largest` maximises the heads chosen, not the members covered. Planted (`ev/extra.py cover`): it picks a, x, y (3) where one host brings in 4. On the four real batches the two agree.
Carry: R12-OWNER-BATCH-BUILDER
- Note: stale-body: the body's `check` command does not reproduce its rows for B and C. Both are in main now, so the default `--main origin/main` leaves `own commits=0` and still prints CHECK ok; `--main <base>` is needed.
Carry: R12-OWNER-BATCH-BUILDER
- Note: job-list: `WHOLE` is a list of its own. `--whole` against the box script finds nothing missing, but its REQUIRED does not hold coverage, mutation, brief_lint, env_drift or finite_boundary.
Carry: dismissed: the box script has no default list to read and is not in the tree
- Note: the claim that `batch_tree_check.py` (5ca0af74) is on no ref of origin was not checked here.
Carry: dismissed: the body discloses it and no result depends on it

## What held

- Replay with a brute force of the reviewer's own (`ev/cover.py`: every choice of heads, merged in sequence, members counted by ancestry): B 8 of 8, D1 5 of 10, tools 5 of 7, the sizes `plan` prints. C (`ev/replay.py`) 3 of 9, and the tool's set is one of the two of that size. Every member is in its joined head.
- `check`: D1 lists d4a8445a and 2a8916ad as NEEDS-REVIEW; tools lists five; C lists f1745e2e and 65772f93 as edited in a clean merge. As the body says.
- Unreviewed member: refused by `plan` (exit 1), and by `build` when written into the plan file, with HEAD unmoved. In `check`, joined but not listed, its commit is NEEDS-REVIEW. Null, one reviewed member: `PLAN members=1 left=0`.
- A real `build` from 2d960d09 stopped at test-barriers, exit 3, on the three files the plan named, the markers left for the seat; run again it reports the open merge and changes nothing. It never resolved a conflict.
- Mutation proof: the five named lines (234, 489, 505, 644, 659), each disabled in a copy, turn the self-test red; unchanged it reads 110 checks, 0 failed. The body's count of 489 mutants was not re-derived.
- Verdict grammar, stages, script selection and shards are called from their owners. No other tool parses `probe/pre-` refs; all 669 verdict-like refs of origin match the tool's pattern.
- Budget: inherited_excess_loc is 810 on main's own export as on this head; the row goes down and no budget is raised. VERSION, manifest, notes and claim files untouched. `selftest_wiring.py --check`: 0 unwired, 0 index gaps.
- Not run here: the gate, the mutation table, any job of the box plan, the red history.

RESULT unlisted_lane_false_reviewed=13 commits (batch B, lane unlisted)
RESULT default_plan_members=14 against 12 with the round-12 roster
