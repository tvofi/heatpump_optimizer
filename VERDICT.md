Fix review: merge 6bde7428e9d11b084e009c266ccc202686d7aed8

bus-nonce: ea535aaa66d412d3652c62846a9aca28

Round 2. This is a delta review of `git diff d714c8b7beedde57ffe957e9d2bdcc4f517cc587 6bde7428e9d11b084e009c266ccc202686d7aed8` plus the body.

## Prior block

- Resolved. Round 1 blocked on `under-scoped`: `tests / closures` was red at d714c8b7be because the closures for `tests/card.mjs` and `tests/manual_plan.py` were stale. Commit f586e02e3f re-derived both closures and added `dev/audit/config/objective.json` to `INERT_EXCEPT`. Commit d8d63225d4 re-derived `tests/entities.py`. I recorded `tests/plan_view.py`, `tests/card.mjs` and `tests/manual_plan.py` afresh at this head (`derive_closures.sh --scripts-from ... --record-only`, all three exit 0). `tests/closure.py check --partial` then reads "committed closures cover every file this run touched" (ev/closure-check.txt). `tests / closures` is green at this head.
- The `INERT_EXCEPT` entry is earned. `tests/card.mjs` now runs `enumerate.py d12-cells`, which reads `objective.json`. Without the entry, the INERT `dev/audit/` prefix would hide that read, and an edit to the file would not select card.mjs.

## Findings

- Round 1's surviving mutant `signature-drop` is still equivalent. This delta does not touch the card. Carry: dismissed: equivalent mutant, already dismissed at round 1, unchanged code

## Evidence

- Main merges in the range (628cc8cd69, 8ad5945ebf, 88a9de2396, 6bde7428e9): each one's `git merge-tree --write-tree` of its two parents gives exactly the commit's tree. They bring only main, and their ledger files were resolved by the in-tree drivers.
- The branch's own commits in the range are f586e02e3f and d8d63225d4. Between them they change only `tests/closures.json` and `tests/closure.py`. No production code, budget, golden or claim file is touched.
- `merge_train.py classify 6bde7428e9 --pr 4341` printed `GREEN 6bde7428e9d11b084e009c266ccc202686d7aed8 pending: none red: none` (rc 0). The only non-success check run is `tests / nightly-status`, which is not in `owed-reds` (ev/checks.txt, ev/owed-reds.txt). The ciproxy ref `ciproxy/4341-6bde7428` reads VERDICT: PASS at this head.
- At the head (ev/): `node tests/card.mjs` ALL CARD CHECKS PASSED. `tests/manual_plan.py` ALL 151 PASSED. `tests/structure.py` STRUCTURE RATCHET PASSED. `tests/closure.py selftest` ALL 118 PASSED.
- `vacuous_probe.py`: PASS, rule A 0, B 0, C 0 (ev/vacuous_probe.txt).
- D12 matrix (owed from round 1): the `tests/card.mjs` loop reads `enumerate.py d12-cells` (230 lines, 88 axes) and maps every axis to a DESIGN §4 row, each running a fixture. Hand mutant: dropping the `language` row gives `FAIL D12 startup: all 88 axes map to a DESIGN §4 row`, rc 1 (ev/mutant-d12-language.txt). The card file was restored and `cmp` shows it identical to the original.
- Figures re-derived: `archscore/score.py --diff origin/main` prints `dS +0.0006 IMPROVES`, `coord_footprint 2493 -> 2492`, as the body states. At this head the structure ratchet passes with lowered budgets. I did not re-derive the per-row structure figures from the first commit.
- Not re-run by me: the EG-B3 null control (deleting `first_solve_pending_bound_s`), because `tests/entities.py` takes a long time to run. It rests on the body and on CI's green.
- `git merge-tree --write-tree origin/main 6bde7428e9`: rc 0, merges cleanly. VERSION, the manifest version, RELEASE_NOTES.md, goldens and claim files are untouched in the three-dot diff.
- Head re-read before the push: `refs/pull/4341/head` is still 6bde7428e9d11b084e009c266ccc202686d7aed8.
