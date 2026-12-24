Fix review: merge cdc8066507ddf1bc33d417e07ff750546c989f4b

pending-ci: gate

Fourth review, the delta c9c44ad6..cdc80665: two merges of main (9e8d9ab5, then c5f7feb5) and no other commit. The verdict at c9c44ad6 (`probe/pre-4885-c9c44ad6`, another review seat's) stands for the change itself.

## The delta

- One hunk was resolved by hand, in `tools/policy/field_coverage.mjs`: main's declaration `pinned tests/structure.py`, marked there as pending until this pull request lands, is dropped. That is the resolution the last verdict tried in a scratch merge, where it read `dead=0`, exit 0. The pull request's other lines in the file are unchanged.
- `tests/closures.json` was resolved by its merge driver as a set union. The second merge is exactly the automatic one.
- 18 of the pull request's 19 files carry the same changed lines as before. The 19th is `field_coverage.mjs`, where the dropped line now includes main's pending note.
- It merges with main d46b45d3 without a conflict. No budget, claim file, version or release note is touched.

## Run at this head

- `agy_cloud_admin_merge.py --self-test`: 95 checks, 0 failed, the last verdict's count.
- `tests/closure.py no-copies`: passes.

## Not run

- `field_coverage.mjs` did not finish within 160 s on this loaded machine, so `dead=0` is not confirmed at this head. pending-ci: gate
- `tests/entities.py`, whose total the last verdict could not confirm either, and the full gate. pending-ci: gate

## Findings

- Note: the last verdict's two merge notes, the `field_coverage.mjs` conflict and the closures conflict, are settled by these merges. Carry: dismissed: resolved at this head
- Note: untested-conjunct: `_is_owner(u) and` in the agent test of `check_reviews` still has no arm; the last verdict measured that it fails safe. Carry: #4645
