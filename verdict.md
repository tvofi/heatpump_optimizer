Fix review: merge 7958a613ee026c453b87ea9338866057736d02b9

bus-nonce: 554f84bf164733a587291b94b647dea3
pending-ci: gate

Carried from cdc80665 (`probe/pre-4885-cdc80665-local`) to the live head. Two merges lie between: 92bc395d has the tree of cdc80665, and 7958a613 merges main d46b45d3. Neither has a hand-resolved hunk, all 18 files of the pull request carry the same changed lines, and the head merges with main 7fb57fa3 without a conflict. No test was run at 7958a613; in the text below, "this head" means cdc80665. One figure below is corrected: the first edition said 18 of 19 files, and it is 17 of 18.

Fourth review, the delta c9c44ad6..cdc80665: two merges of main (9e8d9ab5, then c5f7feb5) and no other commit. The verdict at c9c44ad6 (`probe/pre-4885-c9c44ad6`, another review seat's) stands for the change itself.

## The delta

- One hunk was resolved by hand, in `tools/policy/field_coverage.mjs`: main's declaration `pinned tests/structure.py`, marked there as pending until this pull request lands, is dropped. That is the resolution the last verdict tried in a scratch merge, where it read `dead=0`, exit 0. The pull request's other lines in the file are unchanged.
- `tests/closures.json` was resolved by its merge driver as a set union. The second merge is exactly the automatic one.
- 17 of the pull request's 18 files carry the same changed lines as before. The 18th is `field_coverage.mjs`, where the dropped line now includes main's pending note.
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
