Fix review: blocked ead95deaced3aac35336ff7745475f220bb82c21 head-moved: measured ead95deaced3aac35336ff7745475f220bb82c21, head is b3b4c343b209e7124a4ed0303ffdb319ae0fd06a

bus-nonce: rev4028-1796242486

## Block

The PR head was force-pushed at 2026-12-02T20:14:57Z, after the dispatch: ead95de became 1a54f01 then b3b4c34. The PR's own diff did not change. Both heads have tree 8330dcc426278293e87a0ebeea7ab058c3840a9a and merge base 5b5d86f (origin/main), and `git diff ead95de b3b4c34` is empty. Still, `review_carry.py ead95de b3b4c34` prints `FRESH-REVIEW` because the push was not a descendant. Every CI run at ead95de was cancelled as superseded, so `merge_train.py classify ead95de --pr 4028` exits 2 (unreadable: `REFUSE selftests: ... instrument-self-tests job 143748635203 concluded cancelled`). This head can never turn green, and the relay refuses a verdict whose head has moved. Re-dispatch at b3b4c34. The content review below covers that head byte for byte, so a re-dispatch only needs to read CI.

## Evidence

- Diff (7 files, all `dev/programme/delivery/<N>.md`): six open-to-merged rewrites for #3998, #4005, #4007, #4008, #4009 and #4011, plus this PR's own open row 4028.md. No production, test or check code (ev/diff-ead95de.patch).
- Each merged row's SHA and title match the REST API: 3998 6aee1e5, 4005 4a08b5f, 4007 379a761, 4008 6235032, 4009 95e30c6, 4011 5b5d86f. All are merged into main (ev/api-facts.txt).
- `python3 tests/delivery_status.py` at the head: `DELIVERY STATUS OK — 6 rowed, 0 pending, 0 overdue`. This re-derives the body's one figure (ev/delivery_status.txt).
- `git merge-tree --write-tree origin/main ead95de`: exit 0, tree 8330dcc. The head sits at main's tip (ev/merge-tree.txt).
- `record_row.py --automerge-check --pr 4028` at the head: `AUTOMERGE REFUSE #4028: #4005: the row is not the API's facts`. The row is the API's facts plus the roster suffix ` (R11-SEAM-inputs-freshness).`, and `GROUP_TAIL` (`[A-Z][A-Z0-9.-]*`) rejects a lowercase group name (ev/automerge_check.txt, ev/group_tail.txt). This is why the PR fell to a manual review seat. The row itself is correct. See Findings.
- CI at ead95de: every non-skipped check run is `cancelled` (ev/checks-ead95de.txt). None concluded red, including the owed-reds set (`tests / mutation`, `tests / typing`, `validate / validate-hacs`), so no `## Red checks` answer is owed at this head. The packet's `red-unanswered` and `required-red` signals for typing, validate-hacs and gate come from those cancellations.
- CI at b3b4c34 when this verdict was written: `WAIT ... pending: gate red: none` (ev/classify-b3b4c34.txt).

## Findings

- `tools/audit/seat/record_row.py` `GROUP_TAIL` (`r" \([A-Z][A-Z0-9.-]*\)\."`) refuses roster group names that contain lowercase letters (for example `R11-SEAM-inputs-freshness`, `R11-SEAM-learners`, `R11-SEAM-store-cells`). Yet `row_line` writes exactly those suffixes from `roster_lib.group_for_branch`. The automerge check therefore refuses its own generator's correct rows, and every record batch with such a group falls to a manual review seat. Fix: widen the class to the roster's group-name alphabet and add a self-test row using a lowercase group. Carry: #3394
