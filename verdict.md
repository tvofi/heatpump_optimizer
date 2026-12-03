Fix review: merge e4eae1f2d556abef34c7f33097f0b0420b9a4cf9

bus-nonce: 9e6b1297ed3d47201dd3335d235cc710
pending-ci: gate

## Round

This is a re-fire. The earlier verdict (`Fix review: merge d5a26c4daff19847f8f4a668f07accb65efedd4f`) was not relayed because its nonce was malformed; it is on probe/rev-4032-rev4032- at tip e093831981a6 and copied to ev/previous-verdict.md. This round reviews only `git diff d5a26c4d e4eae1f2` and whether that verdict's findings are resolved. The role contract's carry rule applies: a verdict carries while the PR's own diff is unchanged.

## Evidence

- RESULT delta: e4eae1f2d5 is a two-parent merge of d5a26c4d and origin/main 7c9ffb609d. Its `--remerge-diff` is empty, so git resolved the merge on its own with no manual resolution. All 53 files in the delta come from main (#4006, #4012), and none of them is one of the PR's 10 files (ev/delta.txt).
- RESULT own diff unchanged: `git diff <merge-base> <head> | git patch-id --stable` gives 9405b3879d0b at both heads: base b622014654 for the old head and 7c9ffb609d for this one. Both diffs are 10 files, +324/-48. The earlier verdict therefore carries in full.
- RESULT the earlier mutants still apply: the 10 killed mutants (ev/previous-mutants.txt) were applied to files that are byte-identical at this head, so they were not re-run. The self-tests that killed them pass unmutated at this head (the null controls): topic_grammar ok, roster_lib 126/0, cloud_dispatch 194/0, handoff_push 7/0 (ev/selftests-head.txt).
- RESULT merge with main: `git merge-tree --write-tree origin/main e4eae1f2` rc 0 at origin/main 1951a954a9. No conflict.
- RESULT earlier finding: its one finding, the out-of-tree carry-0 harness, was dismissed because an in-tree self-test pins the behaviour. That self-test passes at this head, so the dismissal still holds. Nothing in the delta reopens it.
- RESULT earlier red-checks answer: the earlier verdict answered governance / policy-docs as a red inherited from main's machinery-ratchet target. Main fixed that in #4012 (re-anchor), which this merge brings in. The review packet at this head shows governance / policy-docs success.
- RESULT reds at this head: the only failing context in the packet's gate digest is `tests / nightly-status`. It is not in the `merge_train.py owed-reds` set, so it is neither answered nor a block.
- RESULT VERSION, manifest version, RELEASE_NOTES heading and claim files: the PR's own diff is unchanged and touches none of them.
- CI: merge_train.py classify was polled every ~67 s from 01:59Z to 02:29Z (28 runs). Every run printed `WAIT e4eae1f2d556abef34c7f33097f0b0420b9a4cf9 pending: gate red: none` (ev/classify.log). The review is complete, so it returns with `pending-ci: gate`.

## Findings

- The earlier verdict's one finding, the carry-0 both-ends figure taken with an out-of-tree harness, stays settled. The in-tree cloud_dispatch self-test check "a design ref the designer pushed in the id's case is read through the lower-case composition" pins the behaviour and passes at this head. Carry: dismissed: behaviour pinned by an in-tree self-test check, unchanged by this merge-only delta
