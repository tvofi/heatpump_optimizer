Fix review: blocked cd137bdc44ddd7ad3429506d93a8bb79acf1f503 ci-red: required tests / closures UNDER-SCOPED at this head, repaired by the bot's bd28b10a80

bus-nonce: 33841751e9d4541c7290519d6e590bb2

## Block

- `merge_train.py classify cd137bdc44 --pr 3869` exits 1: `RED cd137bdc44ddd7ad3429506d93a8bb79acf1f503 pending: none red: gate` (ev/classify.txt, ev/classify.log). The deciding red source is `tests / closures` (job 141202878208, run 46216373362), which is required and in `owed-reds`. It printed `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tests/features_plan.py`, the same for `tests/edge.py`, and `2 closure(s) are stale`. aee04b9c6b added the seam script without adding it to the closures of the two scripts that read every tracked test file. A red head takes no `merge` (C8).
- The repair already exists. github-actions[bot]'s bd28b10a80 `ci: re-record closures` is the PR's head now. It adds `tests/features_plan.py` to those two closures and re-records seconds; nothing else changes (ev/bot.diff). `review_carry.py cd137bdc44 bd28b10a80` prints `CARRY`, so every measurement below holds at bd28b10a80. Its delta is `tests/closures.json` alone, and its CI is in progress. Re-dispatch at bd28b10a80 needs only its live required checks (step 12).
- Note: root-cause-unanswered: tests / closures. The body's `## Red checks` does not name this UNDER-SCOPED red. `ci-autofix.md` answers it by naming it, and the bot commit is that repair.

## Summary

Round 6 of #3869 (a re-cut from the fourth round is the orchestrator's call; this round's delta is test-only); a delta review (fix-review.md step 12) against the `merge` verdict at 6d2f691972 (`review/3869` c4140bbe). `review_carry.py 6d2f691972 cd137bdc44` prints FRESH-REVIEW: the branch's own commits fa996a47a2, a0dde57881, c73164d130 and aee04b9c6b change its content. The three-dot `custom_components/` diff at the new head is byte-identical to the one at the reviewed head, so no production delta widens the review. The delta is the T7b check, its four killed_by pins, the `module_excess_loc` re-record (down), and the move of the mode-legs checks into the new seam script `tests/features_plan.py` with its wiring and the `tests/ci_budgets.json` raise.

## Evidence

- Head: `cd137bdc44ddd7ad3429506d93a8bb79acf1f503` (ev/HEAD.txt), the PR body's `## Head`. `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (ev/merge-tree.txt).
- Production delta: `git diff $(merge-base)...<head> -- custom_components` is identical at 6d2f691972 and at cd137bdc44 (ev/prod-delta.txt).
- Seam script: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head prints `ALL 27 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0, in 6 s (ev/fp.log).
- Move fidelity: of the 494 non-blank lines aee04b9c6b removes from `tests/features.py`, 475 occur verbatim in `tests/features_plan.py`. The other 19 are features.py's own in-place compactions onto `_ML_OFF` (the five options-off fixtures, `_rp2_inp`, `_dsp_i49_legs`), which keep the same values. My own line-match definition, not the body's.
- Freeze: `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`; `--seam tests/features_plan.py` prints `plan`. `tests/structure.py`: `ok module_excess_loc 21582 <= 21582`, `STRUCTURE RATCHET PASSED`. The re-record lowers the budget (ev/freeze-structure.txt).
- Mutation proof (step 1): `mutation_table.py --anchor <a> --scripts tests/features_plan.py` was run for every killed_by pin naming `tests/features_plan.py`. It includes the three T7b anchors, `duty_legs.py:_with_minimums` GUARD_OFF 4c27fbc3, CMP_BOUND 4c27fbc3 and GUARD_OFF 463d143f, and each run is preceded by the table's own NULL_COMMENT null control, which survived. Result: all 42 pins print `PIN RE-VERIFICATION: N reproduced, 0 not reproduced, 0 not re-verified` (ev/pins.txt). The mutation proof holds: removing each guarded line fails `tests/features_plan.py`.
- Raise (step 14): `script_runs_per_push` 56 -> 58 and `script_runs_full_case_pr` 68 -> 70 come from the one new script, counted once by closures and once by coverage, under mandate 6893738184 (scope all). The freeze's design (`dev/audit/harnesses/features_freeze.py` docstring: "New tests go to a seam script"; "A seam script is created by the first PR that needs it") leaves no payment short of growing the frozen file. The four payments the body lists are each refused by that design or by rule 2. I found no further payment that improves code. The architecture score moves dS +0.0000 for the move alone (body).
- Claims (step 4): the branch's three-dot `tests/golden/claimed_drift.txt` delta is identical to the reviewed round's. `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched by the three-dot diff (step 5).
- Owed reds: `merge_train.py owed-reds` (ev/owed.txt) does not contain `tests / nightly-ha (2025.2.0)`, `tests / nightly-ha (stable)` or `tests / nightly-status`, the reds in the packet's digest, so none is owed an answer.
- CI at this head: RED on `gate` via `tests / closures` (## Block). The other reds, `tests / nightly-ha (2025.2.0)`, `tests / nightly-ha (stable)` and `tests / nightly-status`, are outside `owed-reds` and unowed. `budget-raise-gate` succeeded (job 141218825741, at the moved head's run).
- Not re-derived: the body's `36 + 22 = 58` `_cir_once_count` is read from the `tests / fast` lanes' success at this head, not re-run here; the T7b `{"off": 0, "heat 10": 2, "dhw 10": 2}` reading is in ev/fp.log's pass.

## Findings

none
