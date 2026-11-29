Fix review: merge 93ec047a1b597484821a7770deba3ebbfebc168d

bus-nonce: a67098cf14b4e4386b981973dfaa3927
pending-ci: tests / mutation-pins (1) through (12)

## Findings

- Note: raise-payment: after this head was cut, a payment the raise rejected became available. `## Raise justification` rejects moving both sections to seam scripts because "no `tests/features_*.py` exists at `origin/main` `6d57b453b2`". That premise holds at this head's merge base, 258b090997. It no longer holds at origin/main 04c40aaed4: #3869 (merged 09:37Z, after this head's 08:21Z commit) adds `tests/features_plan.py` and pays the `ci_budgets.json` raise for it (`script_runs_per_push` 56 -> 58, `script_runs_full_case_pr` 68 -> 70). `features_freeze.py --seam tests/features.py` homes this group's own span, `R11-OUTSIDE-START-APPROACH: a run's first steps ...`, in `plan` (`ev/seam_homes.txt`). On current main, that span can move to `tests/features_plan.py` without a `ci_budgets` raise. That would shrink this raise to #3805's `surface` span and its lines. This is not a block. The head merges cleanly, and the freeze holds on the merged tree (`ev/freeze_merged_with_main.txt`). The move also has a cost: the block's coordinator helpers come from `tests/features.py`'s prelude, and a seam script may not import that file, so the helpers would have to be copied. Neither side is clearly sounder code. The raise merges only on an approving review at this head (budget-raise-gate), so that approver weighs this payment, which the body does not list. Carry: dismissed: the budget-raise-gate approval at this head decides it, and the train re-proves the freeze on current main
- Note: round: this is the fifth review of #3907. fix-review.md owes a re-cut from the fourth round, and the previous verdict says so. This head repairs that round's block (the freeze refusal), so the re-cut question is the orchestrator's dispatch decision, not this seat's. Carry: dismissed: dispatch decision, already recorded in the fourth verdict
- Note: ruling-citation: the body says "The owner's freeze ruling for this pull request names this path", but gives no comment id or `RULINGS.md` line. This seat found none in `dev/programme/RULINGS.md` at origin/main, and the PR's two owner reviews (6098407582, 6101228622) approve only the `module_excess_loc` +49 raise. Paperwork; the gate is the approving review itself. Carry: dismissed: paperwork, the approving review at this head is the gate's own answer

## Evidence

- Head measured: 93ec047a1b597484821a7770deba3ebbfebc168d (`ev/HEAD.txt`), the body's `## Head` SHA. Round: fifth review, a later round over 4eb26dc4af608fb60e504989ea344677ac0e862f (verdict `introduced-red`, the features.py freeze). Scope: delta (fix-review.md step 12). The packet (`ev/review-packet.md`) printed `full (first round: no --reviewed-head)` because no reviewed head was passed to it. `review_carry.py 4eb26dc4af 93ec047a1b` prints `FRESH-REVIEW`, so the earlier verdict does not carry.
- Roles drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty at origin/main 04c40aaed4.
- Delta isolated: `git merge-tree --write-tree 258b090997 4eb26dc4af` gives tree cef49326d1. `git diff --stat cef49326d1 93ec047a1b` shows `tests/features_frozen_budgets.json` (+4 -2) and `tests/golden/claimed_drift.txt` (+1 -1, the merge driver re-ordering main's `config_flow` claim line; the line set is unchanged) (`ev/delta.txt`). The delta has no production change and no test-text change, so step 12 does not widen.
- Prior block resolved: `python3 dev/audit/harnesses/features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))` at the head (`ev/freeze_head.txt`) and on the head merged with origin/main 04c40aaed4 (`ev/freeze_merged_with_main.txt`). CI's `tests / fast (3.14, 1/4)` is `success` at this head (packet digest).
- The raise's figures, re-derived:
  - `wc -l tests/features.py` at the head is 107359.
  - `git diff --numstat 258b090997...93ec047a1b -- tests/features.py` reads `1574 25`, net +1549.
  - 258b090997's manifest reads `lines: 105810`, and 105810 + 1549 = 107359.
  - The two span ids added are the ones the fourth verdict's refusals named.
  - `seam_pins` is unchanged (`{}`).
- The raise's payments, judged (step 14):
  - Netting the lines out deletes working checks, which CLAUDE.md rule 2 refuses.
  - A reformatting compression is a mechanical shape that improves no code.
  - The seam move is judged under `## Findings`.
  - `#3805` at 0449bbad15 records the same raise for its own span (`efe1c3be7c`), so the DHW-runs span id agrees across the two PRs.
- Hand mutants re-driven at the head. Block run: `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude "exec(open(P).read())" "R11-OUTSIDE-START-APPROACH: a run's"`, with P from `--emit-prelude`.
  - Control: `ALL 24 FEATURES BLOCK PASSED` (`ev/block_head.txt`).
  - M4, `optimizer.py:351` `space if descent else runs.received(` replaced by `runs.received(`: `1 of 24 FEATURES BLOCK FAILED` (`ev/mut_M4.txt`).
  - Case 8a, `coordinator.py:6314` `approach=draw_range.solve_approach(...)` replaced by `approach=None`: `1 of 24 FEATURES BLOCK FAILED` (`ev/mut_case8a.txt`).
  - Each mutant was restored, and the tree was left clean.
- Structure: `PYTHONPATH=tests/hastub python3 tests/structure.py` at the head reads `RESULT module_excess_loc=21655` and `STRUCTURE RATCHET PASSED`. The three-dot `module_excess_loc` 21606 -> 21655 is the +49 inherited from #3805, approved in owner reviews 6098407582 and 6101228622. The other moved rows only lower (`class_excess_loc`, `in_function_copies`, `methods_over_200`).
- Merge with main: `git merge-tree --write-tree origin/main 93ec047a1b` exits 0 at origin/main 04c40aaed4. It prints `LEDGER-MERGE: resolved` for `tests/structure_budgets.json` and `tests/closures.json`, and `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` (`ev/merge_tree.txt`).
- `VERSION` (10.1.8), `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- CI: `merge_train.py classify 93ec047a1b --pr 3907` was polled about every 67 s from 09:43Z to 10:17Z (31 runs). Every run read `WAIT 93ec047a1b597484821a7770deba3ebbfebc168d pending: gate red: none` (`ev/classify_poll.txt`), with `tests / mutation-pins` shards 1 to 12 queued or in progress. Everything else at this head is concluded: `tests / fast` 1/4 to 4/4, `coverage`, `coverage-ratchet`, `closures`, `typing`, `replay`, `arch-instrument`, `instrument-self-tests` and `arch-score` are all `success`.
- Other reds in the packet digest:
  - `budget-raise-gate` is the approval this verdict precedes.
  - `tests / mutation` is the ADDED UNPINNED red that `mutation-autofix` repairs (ci-autofix.md).
  - `tests / nightly-status` grades main and is outside the owed set (`ev/owed_reds.txt`).
  - `gate` (job 141287328034) concluded failure, and classify reads its gate-red set as none. No red at this head is owed a `## Red checks` answer beyond the ones above.
- Not re-derived by this seat: the harness-arm figures, the axis grep counts, the closures counts and the architecture-score dS. A delta round with no production change does not reopen them, and CI's `arch-score` is `success` at this head.
