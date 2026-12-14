Fix review: merge 2fe87cd2c2b132dfae650e7386941677bd75bade

bus-nonce: 05598f5ad08e496a935c93bef3c5baea

## Review scope

This is a delta review over the previously reviewed head `907894c7d434247b6375ee9b6ae330f5b500b5b8` (note: the dispatch cited `907894c79a8d8df142fd112921e7f76ebde6cb90`, while `origin/verdict/4240` and the branch ancestry record `907894c7d434247b6375ee9b6ae330f5b500b5b8`), and the ninth verdict round on `#4240` (3 earlier blocks, 5 earlier merges).

The non-`origin/main` commits from `907894c7d4` to `2fe87cd2c2b132dfae650e7386941677bd75bade` are strictly `origin/main` merges plus budget/claim sync:
1. `d0f6799453` merges `origin/main` `2757ee47d5` (`tree == git merge-tree --write-tree` of its parents, no hand resolution).
2. `7fbfd2ff8d` + `c9db4841e4` re-record `tests/structure_budgets.json` `class_excess_loc` `16759 -> 16740` against `2757ee47d5` (preserving the same `-19` improvement; `module_excess_loc` follows main's `21597`).
3. `2f38104e69` and `44f79669cc` are automatic `ci: merge main` commits (`4ab5055252` and `cd24b20638`; each `tree == git merge-tree --write-tree` of its parents).
4. `2fe87cd2c2` merges `origin/main` `94b29e2557` (`v10.4.6` stamp) and resolves the `MERGE-CLAIM` conflict in `tests/golden/claimed_drift.txt`: `claims-for: 10.4.6` and the `v10.4.6` header are adopted, main's inherited `#4183` `start_below_band` claim and main's `config_flow` claim (already baked into `94b29e2557`) are dropped, the branch's three active claims (`start_below_band`, `away_setback`, `mild_windy_rain`) are retained, and every `# may-drift:` line is byte-identical to `94b29e2557`.

Comparing the three-dot diff against `origin/main` at `907894c7d4` (`849b45b799..907894c7d4`) with that at `2fe87cd2c2` (`94b29e2557..2fe87cd2c2`) shows zero added, deleted, or modified `+`/`-` hunks across `custom_components/` and across all 19 other branch-touched files; only `tests/golden/claimed_drift.txt` and `tests/structure_budgets.json` differ for the `v10.4.6` stamp and main merge sync (`ev/delta_check.txt`). The production delta is zero, so review scope is not widened.

## Findings

None in this delta. (Out-of-scope `M3` `extra_starts` survival on `tests/features.py`'s `_ss_` block was already dismissed in prior verdicts and remains dismissed in `carry_audit.py`.)

## Evidence

- RESULT delta equivalence (`ev/delta_check.txt`): `git diff` comparison across three-dot diffs at `907894c7d4` vs `2fe87cd2c2` confirms the exact same 22 changed files, zero `+`/`-` diff in `custom_components/` and all non-claim/non-structure files, and `git merge-tree --write-tree` parity for `d0f6799453`, `2f38104e69`, and `44f79669cc`.
- RESULT claims (`ev/claimed_drift_diff.txt`, `ev/claims_only.txt`): `tests/golden/claimed_drift.txt` at `2fe87cd2c2` sets `claims-for: 10.4.6` (matching `VERSION`), preserves every `# may-drift:` line from `94b29e2557`, and retains only the branch's `start_below_band`, `away_setback`, and `mild_windy_rain` claims. `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only` prints `claims hygiene: origin/main ok` (`rc=0`).
- RESULT structure (`ev/structure.txt`): `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` (`class_excess_loc=16736 <= 16736`, `module_excess_loc=21592 <= 21592`). `origin/main` records `16755` and `21592`, so `class_excess_loc` is 19 below main and no row exceeds main.
- RESULT carry audit (`ev/carry_audit.txt`): `python3 -I tools/audit/carry_audit.py check` on the PR `#4240` body and issue comments prints `CARRY-AUDIT: 25 finding item(s): 25 routed, 0 unrouted, 0 bad destination(s)` (`rc=0`).
- RESULT CI and approval (`ev/checks.txt`, `ev/head.txt`): `merge_train.py classify 2fe87cd2c2b132dfae650e7386941677bd75bade --pr 4240 --stage review` prints `GREEN 2fe87cd2c2b132dfae650e7386941677bd75bade pending: none red: none stage: review ready cause: none reds: none` (`rc=0`). `gate`, `budget-raise-gate / budget-raise-gate`, `pr-contract / pr-contract`, `tests / replay`, and all `tests/*` checks are `success`. `@tvofi` approving review at `2fe87cd2c2b132dfae650e7386941677bd75bade` is posted (`2026-12-14T04:04:39Z`).
- RESULT merge, roles, and version (`ev/merge_tree.txt`): `git merge-tree --write-tree origin/main 2fe87cd2c2b132dfae650e7386941677bd75bade` exits 0; `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty; `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` match `94b29e2557` and `origin/main` with zero branch diff.
- RESULT head re-read and carry check (`ev/head.txt`, `ev/review_carry.txt`): all checks above were measured on the dispatched target head `2fe87cd2c2b132dfae650e7386941677bd75bade`. Upon pre-push re-read, the live PR head moved by automatic `ci: merge main` (`902112c32f`) to `054ac4e2a782465e495bb12f2e8eb4c29b82ec26`. `review_carry.py 2fe87cd2c2b132dfae650e7386941677bd75bade 054ac4e2a782465e495bb12f2e8eb4c29b82ec26` prints `review_carry: CARRY` (0 of 1 branch-only commits are non-merge), confirming the PR's own diff is unchanged and all figures measured at `2fe87cd2c2b132dfae650e7386941677bd75bade` survive.
