Fix review: merge db4c8c6ffa8d763f12c9871a87c9eb0aba245133

bus-nonce: 894f1756850d7661049b63b712be8c36

## Scope

This is a delta re-review under fix-review.md step 12, at least the fourth round. Earlier verdicts were given at 81b547365806, 1ace291d7b and a7a566c4 (merge, nonce b65df40a). `review_carry.py a7a566c4 db4c8c6f` prints FRESH-REVIEW because 3ffa64bc is not git's automatic merge. The delta merges origin/main 5c7dbfa97d (the v10.4.5 stamp, #4155 and #4258). I took main's own changes out by comparing git's automatic merge of 3ffa64bc's parents (`git merge-tree --write-tree a7a566c4 5c7dbfa97d`, tree eb9dcf9ed5, which keeps the conflict markers) with 3ffa64bc's tree. They differ in exactly five files (`ev/resolution_vs_automerge.diff`):
- coordinator.py imports: both sides are kept. The flow_meter import has this branch's `cop_scale_step, learns_cop`, and the power_guard import has #4155's `has_lever`. All three are used: lines 3957, 4647, 5298 and 5392.
- tests/config_flow_steps.py `_PREDICATE_PAIRS`: both "COP sensor" and "guard lever" are kept.
- tests/golden/claimed_drift.txt: only this branch's `config_flow` claim is kept, under the stamp's emptied list. The plain figure is corrected from 216 -> 218 to 214 -> 216.
- tests/golden/config_flow.json: re-recorded.
- tests/structure_budgets.json: `class_excess_loc` is 16805 (the ledger driver wrote 16802).

The delta's only production change is the import hunk. It adds no behaviour, and an import that resolves wrong fails at the first call, which CI's lanes reach. So the review is not widened.

Raise lines, for approval under mandate 6893738184. Each was measured by `python3 tests/structure.py` at the head and at origin/main 5c7dbfa97d (`ev/structure_head.txt`, `ev/structure_main_5c7dbfa9.txt`):
- Raise: `class_excess_loc` 16804 -> 16805 (+1).
- Raise: `module_excess_loc` 21524 -> 21559 (+35).
- `max_class_loc` is 7522 at both, so it is not raised.
- These are the same +1 and +35 that the earlier verdicts judged at 1ace291d7b and a7a566c4 (no-payment-exists there). The delta adds no code, so no new payment exists.
- The body's `## Raise justification` carries these merged-tree figures, and its payment (7) carries `Architecture score: dS +0.0012`.

## Evidence

- RESULT resolution: compared with git's automatic merge, the hand resolution keeps both sides of each conflict hunk (`ev/resolution_vs_automerge.diff`).
- RESULT mutants on the resolved hunks: 4 of 4 are KILLED (`ev/mutants.txt`).
  - Deleting the "guard lever" pair: `[unflipped 1 of 11]`, `1 of 881 checks FAILED`.
  - Deleting the "COP sensor" pair: `[unflipped 2 of 11]`.
  - Dropping `has_lever` from the import: `NameError` in tests/features_inputs.py.
  - Dropping `cop_scale_step, learns_cop` from the import: `NameError: name 'learns_cop'`.
- RESULT golden: `golden.py --record --only config_flow` at the head leaves `tests/golden/config_flow.json` byte-identical.
- RESULT the claim's figures (`ev/find_setting_counts.txt`), counted against origin/main's golden:
  - Plain `find_setting` options go 214 -> 216, adding `heat_pump_cop_entity` and `cop_learning_enabled`.
  - Seeded options go 241 -> 245, adding all four keys.
  - None are removed.
  - The claim text matches. The pre-merge head a7a566c4 read 218/245.
- RESULT claim files: `git diff origin/main db4c8c6f -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` adds only this branch's `config_flow` line. `env_drift.py --claims-only origin/main` prints `claims hygiene: origin/main ok`. `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all` (rc 0) prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes` (`ev/env_drift_all.txt`).
- RESULT structure: every recorded budget equals the head's measurement (`STRUCTURE RATCHET PASSED`). Against main's file, only `class_excess_loc`, `module_excess_loc` and `recorded_at` move.
- RESULT VERSION, the manifest and the RELEASE_NOTES heading show no diff against origin/main.
- RESULT `git merge-tree --write-tree origin/main(980d2c9e39) db4c8c6f` exits rc 0.
- RESULT vacuous_probe (proto/vacuous-probe) at the head, base 5c7dbfa97d, with the live body: `PASS -- rule A 0, B 0, C 0 (17 line revert(s))`. This resolves the previous verdict's stale line-number note.
- RESULT CI: `merge_train.py classify db4c8c6f --pr 4175` exits rc 4, APPROVAL-OWED (`ev/classify.txt`). Its only red is the budget raise's approval, so the head is judged GREEN.
- RESULT live check-runs at the head (`ev/checks.txt`): the completed reds are `budget-raise-gate / budget-raise-gate` and `gate`. Both are in the owed set (`ev/owed_reds.txt`), and the body's `## Red checks` answers both. The PR head was re-read as db4c8c6f before the verdict.
- RESULT head moved after measurement. At 12:25Z the PR head became ee93e82788849007b1d5bc881b4b1a2d36b7d618 (`ci: merge main`, github-actions), which merges origin/main 3a96a0182a (#4183) into db4c8c6f.
  - Its tree bb4787744f equals `git merge-tree --write-tree db4c8c6f 3a96a0182a`, the drivers' automatic merge. That merge's output includes `MERGE-CLAIM: resolved` for claimed_drift.txt (a union keeping #4183's `start_below_band` and this branch's `config_flow`) and the ledger rows 16778 / 21581.
  - The PR's own diff (`git diff 3a96a018 ee93e827` against `git diff 5c7dbfa9 db4c8c6f`) is unchanged: 73 files, +1243/-154 at both. It differs only in claim-file context and in the budget base, and the deltas are still +1 and +35.
  - `review_carry.py db4c8c6f ee93e827` prints `CARRY` (`0 of 1 branch-only commit(s) are non-merge`). An earlier run against a stale origin/main printed FRESH-REVIEW.
  - This verdict therefore carries to ee93e827 under step 12 if CI is GREEN there; a red never carries. Every number above was taken at db4c8c6f, and none was re-taken at ee93e827.
- RESULT D12: the delta adds no behaviour on any D12 axis. The matrix reviewed at a7a566c4 stands.

## Findings

- Note: recorded-at: `tests/structure_budgets.json` keeps the branch's `recorded_at` 2c6ade6f, not main's f5c94d305a. Every row equals the merged-tree measurement, so this is bookkeeping only. Carry: dismissed: the stamp re-records recorded_at; no row is affected
