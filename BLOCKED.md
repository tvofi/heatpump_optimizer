# BLOCKED: body-4809-w2b

The body is written and passes `prepr.sh --body-check`, but `body_push.sh` refuses to publish it, so `handoff-body/r12-fix-4809-w2b` does not exist.

Head: `5a7fd4e22427956b6a614df0ef65f7a1a32e993c` on `handoff/r12-fix-4809-w2b`.
Body: `BODY.md` at `a3fc5ca325c4acf908837b97917b05e90f36bbdb` on `handoff-wip/r12-fix-4809-w2b-body`, naming that head.

## The refusal

`review_packet.py handoff`: `REFUSE hot-file: own-pr: ambiguous, #4878 and #4809 both qualify; neither is excluded from the hot-file rule`.
Wave 2b carries the whole head of #4878, so both open pull requests are ancestors of this head. `own_pr` has no tie-break, and no flag, body line or topic form names the pull request. It clears when #4878 merges or closes. Replacing the packer through `HPO_HANDOFF_PACKER`, or pushing the ref by hand, would skip the check, so neither was done. The tooling freeze rules out changing `own_pr`.

Question: wait for #4878 to merge and then rerun `body_push.sh r12-fix-4809-w2b BODY.md` at this head, or publish the kept body another way?

## What changed

- `bcd41aa8cd51` conflicted with main `114a0cb4cb6b` in `dev/audit/config/class_ratchet.json`, so main was merged (`ffd2a7c30667`). Three classes from #4878 gained the `reads` main now requires, and `P1` is recorded down from 80 to 75.
- Main moved to `957fc661c1da` and conflicted in `tests/closures.json` without the local merge driver, so it was merged too (`5a7fd4e22427`). No file under `custom_components/` changed in either merge.
- The review verdict names `bcd41aa8cd51`; both merges are after it.
- Main moved again during the run. A `merge-tree` without the driver against main `0bd38e01a525` reports no conflict.

## Decisions waiting

- `budget-raise-gate` will be red: `bcd41aa8cd51` dropped one dead span id from `tests/features_frozen_budgets.json`, which the gate reads as a raise. tvofi approves at the head, or one line restores the id; the restore was tried in a scratch worktree and the freeze check holds.
- `tests/doc_claims.py` is red on one comment from #4888, already split at #4888's head `d9816a94a5`. Merge #4878 and #4888 before #4809.
