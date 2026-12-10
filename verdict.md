Fix review: merge 0c10be5483d8a03fa90cb86e579ed1f6a758b08c

bus-nonce: 23ecf4319d0337587cfabdf710aa6431
pending-ci: gate

## Evidence

- RESULT scope: delta over reviewed head `13ead2cb94a44866507366b886ec07976e6ca74c`, the packet's `## Review scope: delta`. The only branch-only commit is `0c10be54`, a merge of main `6ece58f6` into `13ead2cb`. This is round 5 of review for this PR, so a re-cut is owed only if it is blocked again.
- RESULT carry: `review_carry.py 13ead2cb 0c10be54` prints `review_carry: CARRY` ("0 of 1 branch-only commit(s) are non-merge"; ev/review_carry.txt).
- RESULT merge resolution: `git merge-tree --write-tree 13ead2cb 6ece58f6` exits 0 with tree `b1b1d6460afa8bb43a2f6e1ed17dbc2a9e61320b`, the same tree as the head. The merge is purely automatic, with no hand resolution. The ledger drivers resolved `tests/closures.json` and the D6 claims register. The branch's own diff against main (`git diff --numstat`) is identical before and after the merge: 23 files, +11465/-42 (`NUMSTAT-IDENTICAL`, ev/merge_resolution.txt). This confirms the body's `## Head` claim.
- RESULT widening: none. The delta brings in main's production code, which this review did not cover. A non-obvious risk to this PR's code would be main adding a key or text that the new fi/nb/da catalogues lack. CI detects that through the key-for-key and placeholder checks in `tests/entities.py` and `tests/card.mjs`, which already caught this class once (`3f7ebee5`). So the review does not widen.
- RESULT previous verdict's findings: the previous merge verdict at `13ead2cb` carried no `## Findings`. Its `pending-ci: gate` is re-read at this head under CI below.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT merge-tree with origin/main: exit 0 (ev/merge_tree.txt).
- RESULT untouched: VERSION, the manifest, the RELEASE_NOTES.md heading, both claim files and `tests/structure_budgets.json` show no diff from the merge base (ev/untouched.txt).
- D12: the delta adds no axis, and no production change is authored here.
- RESULT CI: `merge_train.py classify 0c10be54 --pr 4192` was polled 26 times over about 30 minutes, at least 60 s apart. Every run printed `WAIT 0c10be5483d8a03fa90cb86e579ed1f6a758b08c pending: gate red: none` (ev/poll.log, ev/classify_last.txt). The live check-runs at this head are only `prelude` and `cancel-superseded`, both queued (ev/checks_live.txt). No red exists, so no `## Red checks` answer is owed. Verdict returned with `pending-ci: gate`, per the brief.
