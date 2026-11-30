Fix review: blocked 38a556747c3fcea4f118d9466da5ee0d3e1d565b tests-lost: the hand merge 0318aa8141 drops the two commit-stage checks (a solve that prices a stop commits both descents and ships the lower; and the choice is live) from both tests/features.py and tests/features_plan.py, so a mutant shipping the first descent survives

bus-nonce: 7c45c686182d0999c4b4a4f97e5f6555

## Scope

This is round 7 on #3907. The last verdict was `merge` at f344041697. `review_carry.py f344041697 38a556747c` prints `FRESH-REVIEW` because `0318aa8141` is not the automatic merge of its parents (`ev/review_carry.txt`). So this round reviews the delta since f344041697 under fix-review.md step 12. There are four branch-only commits:
- `030f36576b`: the bot's `ci: re-record closures`, touching `tests/closures.json` only.
- `0318aa8141`: a hand merge of origin/main `958c1df78f`. Two files conflicted, `tests/features_frozen_budgets.json` and `tests/features_plan.py`.
- `05d1f9a20d` and `38a556747c`: automatic merges.

No production line was resolved by hand. `custom_components/optimizer.py` auto-merged main's #3960. The review widens to exactly the `tests/features_plan.py` resolution, because that is where reviewed test functionality was lost.

## Block

Before this merge, the two checks lived in different files on each side:
- On origin/main (`4ef8f59891`), they are in `tests/features.py`'s `R10-DUTY-SWITCH-PLANNER-PRICE` block, at lines 99232 and 99244 there.
- At the prior head f344041697, they are in `tests/features_plan.py`'s R11-OUTSIDE-HONEST-DHW-RUNS span. This PR moved them there in `8c774127a2`, as its body says.

At this head, the PR's `tests/features.py` side deletes them, which auto-merged. The `tests/features_plan.py` conflict was resolved to main's text of the HDR span. Main's copy of that span never carried them, so they are now in neither file. `git grep 'commits both descents and ships the lower'` returns nothing at the head (`ev/check_presence.txt`). The head's `tests/features.py` still says "That it ships the lower of the two is pinned at the commit stage, in tests/features_plan.py's R11-OUTSIDE-HONEST-DHW-RUNS span" (`ev/dangling_comment.txt`), but no such pin exists. The resolution diff is `ev/resolution_0318aa81_vs_parent1_features_plan.diff`.

The mutant (`ev/mutant_first_descent.diff`) is in `optimizer.py` `_commit_runs`. It replaces `min((_best_runs(...) for space in relaxed), key=lambda c: c[0])[1:]` with `next(iter(...))[1:]`, so the stage ships the first descent's committed plan instead of the lowest-scoring one. Results:
- Head `tests/features_plan.py`, unmutated: `ALL 96 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (`ev/run_head_null.log`).
- Head `tests/features_plan.py`, mutated: `ALL 96 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0, so the mutant SURVIVES (`ev/run_head_mut.log`).
- f344041697's `tests/features_plan.py`, run on this head's production tree, unmutated: `ALL 97 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (`ev/run_prev_null.log`). This is the null control.
- The same script, mutated: `2 of 97 FEATURE CHECKS (PLAN SEAM) FAILED`, rc 1, so the mutant is KILLED (`ev/run_prev_mut.log`). The two FAIL lines are exactly the two lost checks, with scores `[[24.506652], [24.558531], [29.70709], [29.123383]]`.

I did not run the head's whole `tests/features.py` under the mutant. Two attempts at running only its `R10-DUTY-SWITCH-PLANNER-PRICE` block collided in their output files, and I killed them by PID. So whether some other check in `tests/features.py` also catches the mutant is not verified. The block does not turn on that question: two checks present on main and at the prior head are gone, and the remaining check text points at a pin that does not exist.

Repair: restore both checks and their `_hdr_st_*`/`_hdr_dsp_solve` fixtures to the HDR span in `tests/features_plan.py`, as at f344041697 lines ~1752-1836, alongside main's new "2d, through the planner" check. Then re-run that script; its count should go from 96 to 98. The body's `## Head` should also describe 0318aa8141's resolution. It currently says only "any resolution inside the code head is described below", and nothing below describes this merge.

## Evidence

- `ev/HEAD.txt` names the reviewed head `38a556747c3fcea4f118d9466da5ee0d3e1d565b`. The PR's head at review is the same SHA (`gh api pulls/3907`).
- Merge with main: `git merge-tree --write-tree origin/main 38a556747c` exits 0 at origin/main `4ef8f59891`, which the head already contains (`ev/merge_tree_main.txt`).
- `tests/features_frozen_budgets.json` resolution: `lines` 105802. The sides were 105803 (PR) and 105871 (main), and the head's `tests/features.py` measures 105802 lines (`wc -l`). The cap moves down to the measured length. `features_freeze.py --check` was not cleanly re-run here: my scratch copy of the prior span file sat in the worktree and drew a seam refusal of its own. CI's `tests / fast (3.14, 1/4)` reports success at this head.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` have no three-dot diff from merge base `4ef8f59891` to the head.
- Production files over merge base...head: 8, the same eight the body lists.
- RESULT mutants=1 killed-by-prior-span=1 survived-at-head=1. The driver was a `git worktree` at the head with an exact-match replacement, then the whole script. The null control is above.
- Review packet (`ev/review-packet.md`): no refusals, and `CARRY-AUDIT: 0 finding item(s)`.

## CI

- `merge_train.py classify 38a556747c3fcea4f118d9466da5ee0d3e1d565b --pr 3907` was polled every ~60 s from 14:06 UTC. Every run printed `WAIT 38a556747c3fcea4f118d9466da5ee0d3e1d565b pending: gate red: none`, exit 3 (`ev/classify_poll.txt`).
- Check runs at the head are in `ev/check_runs.txt`. Two are `failure`:
  - `tests / mutation`: `MUTATION TABLE REFUSED -- 1453 unpinned site(s) against 1357 ... 96 of them added by this diff`. This is the killed-unpinned-mutant red that `mutation-autofix` repairs (ci-autofix.md); the `tests / mutation-pins` shards were running when I read the checks.
  - `tests / nightly-status`: outside the owed-reds set.
- This verdict's block rests on the test loss, not on CI.
