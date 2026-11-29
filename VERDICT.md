Fix review: merge b7221a2a93e37b4f867a4ebe62ad15e62fcc42be

bus-nonce: f11a1855aa678899b947b947c6fd6077

## Scope

Round 9 of review on #3870 (verdicts at 9f133225, ef876fec, 61e49d1d, 2c1ab822, 1a0d1351, 5f8e2cdb, e3d8f5c6, 1fd2d7a6, and this one). The last `merge` verdict was at `1fd2d7a67e522d49798b5a04e49f615767454b21`. `review_carry.py 1fd2d7a67e b7221a2a93` prints `FRESH-REVIEW`, so this round is that delta (fix-review.md step 12). `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract read is current.

The production diff (`custom_components/`, three-dot against each head's merge base) is the same at both heads. The one changed context line is main's `frost_hold` in `__init__.py`'s import list, which this PR does not write (`ev/prod_diff_at_1fd2d7a6.diff`, `ev/prod_diff_at_head.diff`). The delta is test and infrastructure only:
- the fault-record span moves out of frozen `tests/features.py` into the new seam script `tests/features_surface.py`;
- 53 ledger rows are re-pointed to the new script;
- the new script is wired into `tests/run.sh`, `case_select.SCRIPTS`, `tests/case_closures.json` and `tests/closures.json`;
- two budget files rise;
- `module_excess_loc` is re-recorded on the main merge.

No production delta, so nothing widens the review (step 12).

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main b7221a2a93` exit 0 (tree d5cfbff8d1). No conflict.
- RESULT version: `git diff --stat <mb>...<head> -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md` is empty.
- RESULT span move: 26 `R.check(` before (old span in `tests/features.py` at 1fd2d7a6) and 26 after (`tests/features_surface.py`). After normalizing the helper renames, only the header, imports, seam-local helper copies and the closing `R.close` differ. `tests/features.py` keeps no line of the span; its diff against the merge base is +4/-0, the four census entries (`ev/span_move_and_golden.txt`).
- RESULT seam script: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` at head printed `ALL 26 FEATURE CHECKS (surface) PASSED`, rc 0 (`ev/features_surface_head.log`).
- RESULT mutation proof (step 1), reviewer's own driver `ev/mutant_driver.py`, each mutant alone against `tests/features_surface.py`, file restored after each (`ev/mutants.txt`). Mutants M1-M7 are all KILLED with rc 1:
  - M1: `_ended` drops `rec.ending`.
  - M2: `async_setup` skips `await old.ending`.
  - M3: a closed row's `late` is forced False.
  - M4: `_release` never sets `closed`.
  - M5: the 200-row ring is unbounded.
  - M6: the save window is off.
  - M7: `_ended` is not registered with `async_on_unload`.
  - Null control: a comment added to `fault_log.py` SURVIVED (rc 0).
  - The moved span still kills the round-2 lifecycle mutants (M1, M2, M7) after the move.
- RESULT ledger: 53 `killed_by` rows name `tests/features_surface.py`, and 0 rows under `killed_by/fault_log.py/` still name `tests/features.py`. CI `tests / mutation` is success at this head; per step 11, I did not re-run the table.
- RESULT structure: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`, `module_excess_loc 21590 <= 21590`. That is a lowered row (21598 -> 21590), not a raise.
- RESULT freeze: `python3 dev/audit/harnesses/features_freeze.py --check` printed `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- RESULT claims (step 4): `claimed_drift.txt` adds one line, the `config_flow` claim, under `claims-for: 10.1.9`, which equals `VERSION` 10.1.9. `tests/golden/` moves only `config_flow.json` and that claim. `golden.py --only config_flow` printed `ALL 1 GOLDEN SCENARIOS UNCHANGED`. `env_drift.py --claims-only` printed `claims hygiene: origin/main ok`. I did not re-run `env_drift.py --all`: no solver input moved in the delta, and the production diff is unchanged since the round that measured it.
- RESULT raise, `tests/ci_budgets.json` (step 14): I re-derived the count with `entities.py`'s `_cir_once_count` enumerations (`ev/once_count.py`, `ev/once_count.txt`):
  - head: closures 37 + coverage-fast 23 = 60, with `tests/features_surface.py` in both;
  - merge base `b34a7a2386`: 36 + 22 = 58, with the script in neither.
  - So the +2 on `script_runs_per_push` is exactly the new script, measured once in each lane. Remove that script and the movement goes away, so it is earned.
  - `script_runs_full_case_pr` 70 -> 72 is the same +2 per the body; I re-derived the per-push row only.
- RESULT raise, `tests/features_frozen_budgets.json` `lines` 105810 -> 105814: `wc -l tests/features.py` reads 105814 at head and 105810 at the merge base.
  - The four lines are census entries (`_FR_STORES`, `_G7B_EXPECTED` x2, `_P6_READ_ONLY`). Each census lives in `tests/features.py` and refuses a missing module or slot.
  - I hunted for a payment the body missed and found none that improves code. Moving a census out of the frozen file would move its whole table, not four lines. Cutting unrelated lines would game the counter (the body's payment 3, correctly refused).
- RESULT arch score: CI `arch-score / arch-score` success at this head; `tests / arch-instrument` success.
- RESULT owed reds in the delta range (step 11):
  - `tests / closures` at b200ec0587: UNDER-SCOPED, answered by naming it (autofix 7eb47bf38d).
  - `tests / fast (3.14, 1/4)` and `gate` at a08e970bae: answered with state (d) and a cheaper detector named (`features_freeze.py --check`).
  - `budget-raise-gate`: answered as the gate's designed red.
  - `tests / nightly-ha (stable)`, `tests / nightly-ha (2025.2.0)` and `tests / nightly-status` are not in `merge_train.py owed-reds`, so they are not owed.
- RESULT CI: `merge_train.py classify b7221a2a93e37b4f867a4ebe62ad15e62fcc42be --pr 3870` exit 4: `APPROVAL-OWED b7221a2a93e37b4f867a4ebe62ad15e62fcc42be 3 budget raise(s), first tests/ci_budgets.json: script_runs_full_case_pr: 70 -> 72 (a cap went up): a raise is the owner's (0013): no decisive review by tvofi (id 70032254) on this pull request`. The only red is the approval for the budget raise, which comes after this verdict, so I judge the head GREEN. Every other required check is success at this head (`ev/classify.log`).

## Findings

- Note: stale-figure: `## Raise justification` states `tests/features_frozen_budgets.json` `lines` 105273 -> 105277. At this head the file records 105810 -> 105814, because main re-recorded the manifest after that figure was written. The +4 growth the body claims holds: `wc -l tests/features.py` reads 105814 at head and 105810 at merge base b34a7a2386. Carry: dismissed: paperwork only; the delta the body states is re-derived at this head under Evidence.
- Note: round-count: this is the ninth review round on #3870, and fix-review.md says a re-cut is owed from the fourth round. Rounds 4 to 8 each returned `merge`. Each later round reviewed only main merges, or repairs that main's newer checks forced (the freeze, the D5 scope cap, the closures autofix). None reopened a reviewed defect, and the production diff has not changed since `1fd2d7a6`. I record this here and do not block on it: per C5, a block needs a code, test or harness defect, and this is not one. Carry: dismissed: no defect recurred across rounds; the round count comes from main-merge churn on a long-open PR, which is the merge train's to schedule.
