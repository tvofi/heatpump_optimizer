Fix review: merge a4fdc4394de1d99d2aee2f568cbdcb4e90ff2cc9

bus-nonce: 93e101944ac80c8b4918d9fcee27007d

Round 2. This is a delta review against the round-1 verdict, which merged ad8d5bdb712cd9765ca6ff639f28fb1a483c2b90 and is on probe/rev-4015-rev4015- at 69f68ec0161c. That verdict went unrelayed because its nonce was malformed. The new head a4fdc439 is ad8d5bdb plus one merge of origin/main (7c9ffb609d). The PR's own diff is unchanged, so the round-1 measurements carry. `review_carry.py` prints CARRY. Every required check is green at this head.

## Findings

- Note: figure: the `boost_press_tail_walk.py` header and the body still say `--flat --shift 1` leaves "five arms over a bound of 0.0002". Round 1 measured six, because `press_480x1_slope3h` reads C +0.0005. This is unchanged at this head because the PR's own diff did not move. The conclusion stands. Carry: dismissed: a miscount in a spent group's record that moves no conclusion; round 1's measured lines are in ev/tail_walk_flat_shift1_full_slope3h.txt on probe/rev-4015-rev4015-
- Note: figure: the daily swing is still stated as "3.0 to 3.5 %". The harness's SWING null reads 0.0301 to 0.0371, and round 1 found the upper end matches neither the absolute nor the relative reading. This is unchanged at this head. Carry: dismissed: a rounding slip in a carried snapshot; the carry already tells the receiving stage to re-measure with boost_freeze_fold_walk.py at its own merge base
- Note: harness: the f120 CONTROL is still degenerate ("random skip of 114 of 114"). No claim rests on it, and it is unchanged at this head. Carry: dismissed: no claim in this PR rests on the f120 control; the receiving stage re-runs the harness under the carry
- Note: harness: `--shift H` also moves the fork through `fork_cycle`'s `min(BOOST_STARTS)`. The null is unaffected, and this is unchanged at this head. Carry: dismissed: the control still varies only the hours relative to the freeze; recorded here for the stage that reuses --shift
- Note: stale-body: `## Red checks` still answers the policy-docs, pr-contract and gate reds seen at ad8d5bdb. All three are green at this head, because the merge brought in #4012's machinery-target re-anchor. The answer was owed and is now given (round-1 root-cause-unanswered resolved). It is now history rather than live state. Carry: dismissed: paperwork describing an earlier head's reds; nothing is owed at this head

## Evidence

- RESULT: head re-read: a4fdc4394de1d99d2aee2f568cbdcb4e90ff2cc9 is the PR head (ev/HEAD.txt; the PR API head.sha matches). Its parents are ad8d5bdb (the round-1 reviewed head) and 7c9ffb609d (origin/main at the merge).
- RESULT: delta `git diff ad8d5bdb a4fdc439` is main's content only: #4006 (cooling autoreturn), #4012 (machinery target re-anchor) and the v10.1.16 stamp. The single branch-only commit is the merge.
- RESULT: own diff unchanged. `git diff 5b5d86ff ad8d5bdb` and `git diff 7c9ffb609d a4fdc439` touch the same four files with 183 insertions. They differ only in one closures.json hunk header (@@ -5322 vs @@ -5442), which is a line offset from main's growth (ev/own_diff_delta.txt, ev/own_diff_stat.txt).
- RESULT: `review_carry.py ad8d5bdb a4fdc439` prints `review_carry: CARRY`, 0 of 1 branch-only commits non-merge (ev/review_carry.txt). So round 1's measurements carry. Those are fold_walk priced and flat, the tail_walk `--flat full slope3h` and `--flat --shift 1 full slope3h` runs, the harness sha1s and the forward-carry check. No re-run was owed, and none was made.
- RESULT: production delta check (step 12): the main merge brings custom_components/ changes (supply_hold, pump_mode, pump_arbiter, coordinator and others), all from #4006, which was reviewed and merged on its own. The PR's harnesses only read production, through `fold_house_heat_loss` and `boost_drift_replay`. CI's gate ran the scoped suite at this head and passed. No widening is owed.
- RESULT: `git merge-tree --write-tree origin/main a4fdc439` exits 0 against origin/main 1951a954 (ev/merge_tree.txt). No conflict.
- RESULT: roles diff from the merge base to origin/main is empty, so the role contract is current.
- RESULT: review packet at this head: Refusals none, Advisories none, CARRY-AUDIT 2 routed 0 unrouted, FIGURES 17 resolved 0 refused (ev/review-packet.md).
- RESULT: round-1 findings: root-cause-unanswered on policy-docs and pr-contract is resolved. The body now answers both, and both are green at this head. The two figure notes and the two harness notes are unchanged, because the own diff did not move. They are re-carried above.
- CI: `merge_train.py classify a4fdc439 --pr 4015` prints `GREEN a4fdc4394de1d99d2aee2f568cbdcb4e90ff2cc9 pending: none red: none`, rc 0 (ev/classify.txt). Live check-runs list 56 runs. The only failure is `tests / nightly-status`, which is not in `merge_train.py owed-reds`, so it is neither owed nor a block (ev/checks_live.txt).
