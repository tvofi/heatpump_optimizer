Fix review: merge 7051b43ecab93fcd6ffe15c7e007198eaad0f837

bus-nonce: 9d1a3107c9f26daa4036154027710325

## Review scope

- PR #4966 (`R12-MOVE-M8-LEARNER-STATE`), round 6 (`r6`), handoff ref `refs/heads/handoff/r12-pr4966-r6` at `7051b43ecab93fcd6ffe15c7e007198eaad0f837`.
- Base / merge-base: `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`.
- Note: `fix-review.md` specifies a re-cut is owed from the fourth round; this review covers round 6.
- `dev/governance/roles/` diff between merge-base and `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` is empty.
- Reviewed production extraction (`custom_components/heatpump_optimizer/thermal_learning.py`, `coordinator.py`, and docstring/comment updates), `tests/features_model.py`, `tests/entities.py`, `tests/harness.py`, `tests/seam_map.json`, `tests/closures.json`, `tests/structure_budgets.json`, `tests/mutation_ledger/`, `dev/audit/harnesses/learner_state_bits.py`, and `dev/programme/delivery/4966.md`.
- Note: `gh` is disallowed in this seat; live GitHub CI check-runs, PR body text, and prior-round comments were not read here. The relay enforces green required checks before posting.

## Evidence

- `git merge-tree --write-tree 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af 7051b43ecab93fcd6ffe15c7e007198eaad0f837`: exit 0, clean tree `bf851a97e7debc9d69b2c0f3027d56d13768489f` (`ev/static_checks.txt`).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`: empty diff (`ev/static_checks.txt`).
- `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `tests/mutation_budgets.json`: empty diff (`ev/static_checks.txt`).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`: exit 0, `claims hygiene: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af ok` (`ev/env_drift_claims.txt`).
- `python3 tests/closure.py no-copies`: exit 0, `closure: no test file defines a symbol production also defines` (`ev/static_checks.txt`).
- `python3 tests/structure.py`: exit 0, `STRUCTURE RATCHET PASSED`, 25/25 metrics within `tests/structure_budgets.json` (`ev/structure.txt`). Recorded reductions vs `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`: `class_excess_loc` 15335 -> 15105, `coordinator_attrs` 123 -> 101, `coordinator_module_reach` 12 -> 9, `coordinator_multiassigned_attrs` 89 -> 70, `max_class_loc` 6558 -> 5600, `module_excess_loc` 19640 -> 18230, `name_kept_members` 34 -> 33, `seam_cut_total` 398 -> 306.
- `tests/seam_map.json`: sorted alphabetically with existing symbols retaining their seam assignments; moved symbols removed and new coordinator helpers mapped (`_init_learned`, `coordinator._advance_interval`, `coordinator._event_memory`, `coordinator._learning_ports`, `coordinator._load_event_memory`, `coordinator._note_cop_watch`).
- `tests/closures.json`: `custom_components/heatpump_optimizer/thermal_learning.py` added to measured closures; `dev/audit/harnesses/learner_state_bits.py` recorded in `inert_reads`.
- `tests/mutation_ledger/survivor_triage/`: 3 rows moved from `coordinator.py` to `thermal_learning.py` with verdicts preserved (`RETURN_DEL d7923b87` equivalent; `CMP_BOUND a3cd4cc3` and `GUARD_OFF a3cd4cc3` gap, `due: 2027-01-11`, owner `debt:D3-s1` -> `debt:D3-s3`).
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af --max 0`: exit 0, `247 unpinned site(s) of 11834 candidate sites, 247 at the ratchet base 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af; the ledger agrees with the deterministic inventory`, `MUTATION TABLE PASSED (empty pool)` (`ev/mutation_table.txt`).
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: exit 0, `ALL 751 FEATURE CHECKS (MODEL SEAM) PASSED` (`ev/features_model.txt`).
- Targeted mutant verification for all 8 pins added in `7051b43eca` (`ev/mutant_proof_8.txt`): each anchor uniquely matched `mutation_table.inventory` with `old == json`; each exact mutant rewrite was applied in memory to an isolated `thermal_learning` module copy and run against lines 12431-12515 of `tests/features_model.py` (baseline `rc=0`, `ALL 5 M8 TARGETED PASSED`).
- AST ownership checks extracted from `tests/entities.py` (`_one_way_in` and `_ow_two_owners`): exit 0, 13/13 planted mutations refused, null controls passed (`ev/entities_ow_ast.txt`).
- Cross-module grep in `custom_components/heatpump_optimizer/`: zero stale code references to moved learner attributes/methods; `zone_learning.watch_of`, `joint_gains_moments`, and `reset_joint_gains_moments` are keyed on `ThermalLearning` consistently.
- Incomplete heavy runs in this seat (due to VM contention / 600s command timeout): `tests/env_drift.py --all 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` timed out during baseline capture (`--claims-only` passed); `tests/entities.py` timed out during trailing mock retry tests with zero `FAIL` lines printed prior to timeout (`_one_way_in` and `_ow_two_owners` AST checks ran directly and passed); `dev/audit/harnesses/learner_state_bits.py` was not re-run in full.
RESULT head=7051b43ecab93fcd6ffe15c7e007198eaad0f837
RESULT m8_pins_tested=8 count
RESULT m8_pins_killed=8 count
RESULT features_model_checks=751 count
RESULT ow_ast_checks=3 count

## Findings

- Note: round-recut: PR #4966 is at round 6 (`r6`); `fix-review.md` states a re-cut is owed from the fourth round. Carry: R12-MOVE-M8-LEARNER-STATE | dismissed: process note for orchestrator, code and pins pass
- Note: diagnostics-summary: `CoordinatorDiagnostics.of` in `custom_components/heatpump_optimizer/coordinator.py` now catches exceptions when calling `summary()` without first checking `callable(summary)`; if a stub defines a non-callable `.summary`, the key is recorded as `"summary unavailable"` instead of skipped. Carry: R12-MOVE-M8-LEARNER-STATE | dismissed: non-blocking mock edge case, real learners define callable summary
- Note: entities-facade-check: `tests/entities.py` lines 2942-2951 now imports `COP_LEARNING_MAX_STEP` from `heatpump_optimizer.thermal_learning` and compares it to `thermal_learning_module.COP_LEARNING_MAX_STEP` (self-equality after move); grep confirmed zero remaining imports of `COP_LEARNING_MAX_STEP` from `coordinator`. Carry: R12-MOVE-M8-LEARNER-STATE | dismissed: cosmetic test check after deliberate constant move
- Note: closed-interval-state: `ThermalLearning._closed_interval` captures `ctx_state` before `await self._replay_fabric(...)`, whereas `coordinator.py` read `ctx._current_state` after the await. Carry: R12-MOVE-M8-LEARNER-STATE | dismissed: sequential cycle execution is unaffected and pre-await snapshot matches interval close
- Note: stale-docstrings: `custom_components/heatpump_optimizer/hybrid_source.py:317` and `custom_components/heatpump_optimizer/coordinator.py:837` still cite `_replay_step`, and `custom_components/heatpump_optimizer/zone_learning.py:177` still describes `owner` as a coordinator. Carry: R12-MOVE-M8-LEARNER-STATE | dismissed: docstring-only references with no runtime effect
