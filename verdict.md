Fix review: merge fd36affc745570082fae6fc7cb1caf0099d406c5

bus-nonce: 5e19539d1e3d4f138ff3122cff9c0a9e

## Summary

Re-fire review of PR #4029. It covers only what changed between the earlier reviewer's head, 37b30d5df7df2193e38c751f5170b9e8649337d5, and this head, fd36affc745570082fae6fc7cb1caf0099d406c5. I also checked whether that verdict's findings are resolved. The earlier verdict is on probe/rev-4029-rev4029- at 1310d0c843fd, and its malformed nonce kept it from being relayed.

The new head is one merge of origin/main into the branch, fd36affc74. The PR's own diff has not changed. The earlier merge base was 5b5d86ff38 and the new one is 7c9ffb609d. The three-dot diff against each base is identical once `index` lines and hunk headers are removed. So by fix-review.md the earlier verdict's code, test and mutation findings carry to this head unchanged.

## Evidence

- RESULT delta: `git diff 5b5d86ff38 37b30d5df7` and `git diff 7c9ffb609d fd36affc74` compare equal once index lines and hunk headers are normalised.
  - The delta file ev/pr_diff_delta.txt is empty, and both patches are in ev/.
  - The PR diff is the same 8 files, +374/-7.
  - Everything else in `git diff 37b30d5df7 fd36affc74` is main's own commits: #4006, #4012 and the v10.1.16 stamp b622014654.
- RESULT merge-tree: `git merge-tree --write-tree origin/main fd36affc74` exits 0 with origin/main at 1951a954a9, so there is no conflict (ev/merge-tree.txt).
- RESULT versions: VERSION, manifest.json, RELEASE_NOTES.md, the claim files and the budgets are still untouched in the three-dot diff. They move in the two-dot diff only, through main's stamp and #4006/#4012.
- RESULT self-tests at this head, run in a detached worktree (ev/selftests_head.txt): merge_train.py 859 checks, 0 failed; gate.py 142 checks, 0 failed; orchestrator_tick.py 398 checks, 0 failed, matching the earlier verdict and the body.
- RESULT earlier findings at this head:
  - The surviving mutant A-conflict sits in unchanged code, so its effect-equivalent dismissal carries.
  - The earlier `governance / policy-docs` red, inherited from main as `nonproduction_merges 453 <= 430 + band 5`, now concludes success at this head. #4012 re-anchored that target. No `## Red checks` answer is owed.
  - The PR title now reads `R11-CARRY-MERGE-TRAIN: carries`, so that half of the earlier body-stale note is resolved. dev/programme/delivery/4029.md still names R11-CARRY-TICK-OWED (see Notes).
  - The earlier figure-unverified note on carry 2 (covering=4) is unchanged. I did not re-derive it either, because the harness and its inputs are unchanged in the PR diff.
- RESULT checks at this head (ev/checks.txt): every required context concludes success except `gate`.
  - The `edit` run 46984886342's gate failed with `FAIL run(s) [46984886944] at this head are still being judged; their gate decides` (ev/edit-gate-tail.txt).
  - The `code` run 46984886944's gate then concluded success at 01:42 UTC.
  - `tests / nightly-status` is red but is not in the owed-reds set (ev/owed-reds.txt), so it is neither answered nor a block.
- RESULT CI classify (ev/classify.log): `merge_train.py classify fd36affc74 --pr 4029` printed `WAIT ... pending: gate red: none` on 40 polls from 01:58 to 02:38 UTC, then at 02:50:54 UTC `GREEN fd36affc745570082fae6fc7cb1caf0099d406c5 pending: none red: none` (exit 0).
- RESULT review packet (ev/review-packet.md): carry_audit reports 3 routed, 0 unrouted and 0 bad destinations. FIGURES: 14 resolved, 1 not verified, 0 refused. The one not verified is the carry 2 figure named above.

## Findings

- Residual: surviving mutant A-conflict, carried from the earlier verdict with the code unchanged. Dropping `m[1]` from `Train.structure_measured`'s guard leaves merge_train's self-test green. `build` still routes a head that conflicts with the base as serial; only the logged reason differs. Carry: dismissed: effect-equivalent mutant (build routes a base-conflicting head serial)

## Notes

- Note: body-stale: dev/programme/delivery/4029.md still names group R11-CARRY-TICK-OWED, while the title, the body and the branch are R11-CARRY-MERGE-TRAIN. That is paperwork, not a block.
- Note: figure-unverified: the carry 2 figure covering=4 (refresh_covering_reruns.py) was not re-derived in this seat or in the earlier one.
