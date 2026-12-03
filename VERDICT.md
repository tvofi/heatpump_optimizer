Fix review: merge 66a6a0ae1ff37680561fef33ea82c56b75ba1c55

bus-nonce: 49740e30fb8c122a1107f726ec34a9a0

## Evidence

- RESULT: round 1, full scope. The diff touches only dev/programme/delivery/*.md (8 rows updated or added, plus the PR's own #4055 row). There is no production, test or harness code.
- RESULT: each row's merge SHA and title matches GitHub's pulls API at review time. #4024 7f3fe47, #4027 17c0fdf, #4042 2bccf08, #4046 e5428f3, #4047 b7083dd, #4048 69c36b4, #4049 2cd0fb5 and #4050 fe7c7b1 all read merged=true, with titles equal to the row text.
- RESULT: `python3 tests/delivery_status.py` at the head prints `DELIVERY STATUS OK — 8 rowed, 0 pending, 0 overdue` (ev/delivery_status_head.txt).
- RESULT: the mutation proof stands in for step 1, because the diff writes no production line. Restoring the #4024 row to its merge-base text and deleting the #4046 row moves the checker to `6 rowed, 2 pending`, which names both rows (ev/delivery_status_rows_removed.txt). So the 8 rows are earned by the diff.
- RESULT: planting a wrong SHA (`0000000`) in the #4024 row still prints `8 rowed` (ev/delivery_status_wrong_sha.txt). The checker does not read a row's SHA, so I checked SHA correctness against the API above instead.
- RESULT: `git merge-tree --write-tree origin/main <head>` exits 0 and prints tree 3178201dbb411d28d454ca8f018d9f805ef216d7. No conflict.
- RESULT: VERSION, the manifest and RELEASE_NOTES.md are untouched in the three-dot diff. The roles diff from merge-base to origin/main is empty, so the contract read is current.
- RESULT: `merge_train.py classify 66a6a0ae1ff37680561fef33ea82c56b75ba1c55 --pr 4055` prints `GREEN 66a6a0ae1ff37680561fef33ea82c56b75ba1c55 pending: none red: none` (exit 0).
- RESULT: the only red at the head is `tests / nightly-status`, and it is not in `merge_train.py owed-reds`, so it is neither answered nor a block.
- RESULT: no finder's harness, no null control, no claim files, no budgets and no figures need a re-run beyond the one figure_lint resolved. The review packet reports carry_audit 0 items, 0 refusals and 0 advisories.
- RESULT: the PR author is hpo-author[bot], and the head SHA I read from the API equals the reviewed head.
