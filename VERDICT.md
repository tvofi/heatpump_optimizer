Fix review: blocked ca326151799d1ecdaf9e3f38131cd08567f4fc95 conflict: content conflict in custom_components/heatpump_optimizer/config_flow.py against origin/main 902112c32f1ebd9b84a54a05c9a55e7e696036a1 (#4001 R11-OUTSIDE-HYBRID-SOURCE-P3B); PR head is DIRTY and fails card C8

bus-nonce: 3f0797e2281febe4434bfbbc8b5905b6

Round 4 of review for PR #4271 (`fix/r11-ai-setup-assistant`, `R11-AI-SETUP-ASSISTANT` part 1: the page save table), delta over Round 3 `merge` at `61ede6e50a8a1f009b4e57c82490a957ba6d2c3e` (`ev/HEAD.txt` names `ca326151799d1ecdaf9e3f38131cd08567f4fc95`). Round 3 returned `merge`; this head moved only to merge `origin/main` `94b29e25578a916950e934e108498efac0b157bb` (`v10.4.6`) via `2045f15fa358bc481931e15ac1db21819663217f`. A `conflict` block is mechanical (`fixer.md`), so no judgment re-cut is owed from this block.

## Blocking conflict (step 13 and card C8)

- While this review was in progress, `origin/main` advanced from `94b29e25578a916950e934e108498efac0b157bb` to `902112c32f1ebd9b84a54a05c9a55e7e696036a1` (`#4001`, `R11-OUTSIDE-HYBRID-SOURCE-P3B`).
- `gh pr view 4271` now reads `mergeable=CONFLICTING`, `mergeStateStatus=DIRTY`, `headRefOid=ca326151799d1ecdaf9e3f38131cd08567f4fc95`, `baseRefOid=94b29e25578a916950e934e108498efac0b157bb` (`ev/live_pr_checks.log`).
- `merge_train.py classify ca326151799d1ecdaf9e3f38131cd08567f4fc95 --pr 4271 --stage review` and `--stage verdict` both exit 1 with `RED ca326151799d1ecdaf9e3f38131cd08567f4fc95 pending: none red: none stage: verdict not-ready cause: conflict reds: none` (`ev/live_pr_checks.log`). Under card C8 (`bus.sh` `post_verdict`), a `merge` verdict is refused while `--stage verdict` reads `conflict`.
- `git merge-tree --write-tree origin/main ca326151799d1ecdaf9e3f38131cd08567f4fc95` exits 1 (`tree=85e88db1ff21de7ae5160c580d126e47079b58bb`) with `CONFLICT (content): Merge conflict in custom_components/heatpump_optimizer/config_flow.py` (`ev/merge_tree.log`). This conflict is off the two claim files: `origin/main` (`902112c32f`) appended `if refused := hy.refusal(merged): errors[CONF_HYBRID_SOURCE_ENABLED] = refused` at the end of `HeatPumpOptimizerOptionsFlow._plumbing_errors` directly adjacent to `def _building_finish(self, cleaned: dict[str, Any], merged: dict[str, Any])`, colliding with PR #4271's `@staticmethod def _building_finish(cleaned: dict[str, Any], merged: dict[str, Any], stored: dict[str, Any])` refactor. `origin/main` (`902112c32f`) also added 8 `_OPTION_FIELDS` rows on `building` (including `_STORED` entities `CONF_HYBRID_SOURCE_COST_ENTITY` and `CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY`) and `_ABSENT_IS_NOT_DEFAULT` entries, while `LEDGER-MERGE` resolved `tests/structure_budgets.json` to `class_excess_loc=16625` / `module_excess_loc=21581` (needing `tests/structure.py` re-verification once the fixer merges `origin/main`).

## Evidence (verified on `ca326151799d1ecdaf9e3f38131cd08567f4fc95` vs `94b29e25578a916950e934e108498efac0b157bb`)

- **Code and design conformance (step 15)**: Delta vs Round 3 (`61ede6e50a`) cleanly merges `#4276` (`R11-D12-clamped-floor`) into `_thermal_save` (`or _silent_floor_errors(flat, stored, CONF_HEAT_PUMP_MIN_POWER)` at lines 2674-2678). `#4175` preservation (`or cop_entity_needs_power(cleaned, stored)` in `_registry_save` at lines 2663-2664; `CONF_COP_ENTITY`, `CONF_COP_SOURCE`, `CONF_COP_SEES_DHW` in `entities_metering`; `CONF_COP_LEARNING_ENABLED` in `thermal_model`) and the `_SAVES` page save table (`_registry_save`, `_thermal_save`, `_preset_save`, `_clear_absent`, `_registry_step`, `HeatPumpOptimizerOptionsFlow._page`, `_building_finish`) match approved `design.md` at `c2f7dd7b69` (part 1 page save table; uncalled assistant module split to part 2 for `dead_top_level_symbols=0`).
- **Live PR checks at `ca32615179`**: All 55 check runs on `ca32615179` (`run 49203581795` attempt 2) concluded `success` or `skipped` (`tests / fast (3.14, 4/4)` failed on attempt 1 `151367612462` on `tests/features_model.py` `R11-NIGHTLY-COLD-RANK P1` and passed on rerun `151404251720`). `tests / mutation` (`151404252670`) re-verified 3/3 invalidated ledger pins (`2682`, `2691`, `3424`, 0 survivors, `MUTATION TABLE PASSED`); `arch-score` (`151404252638`) scored `dS +0.0000 NULL`; `pr-contract` (`151406388539`) passed (`0` errors, `FIGURES: 8 resolved`, `CARRY-AUDIT: 2 routed, 0 unrouted`); `tests / fast (3.14, 3/4)` (`151404253226`) passed `tests/env_drift.py --all 94b29e25578a916950e934e108498efac0b157bb` (`NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56 committed fixture(s)`).
- **Local targeted checks**:
  - `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 902 checks PASSED`, `RESULT flow_checks_covered=687/687 checks`, `RESULT options_steps_covered=25/25 pages` (`ev/config_flow_steps.log`).
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc` `16755 -> 16615`, `module_excess_loc` `21592 -> 21525`, zero widened budgets vs `94b29e2557`, `ev/structure.log`, `ev/budgets-diff.patch`).
  - `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 104 FEATURE CHECKS (inputs) PASSED` (`ev/features_inputs.log`).
  - `GOLDEN_MODE=strict PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow`: `ALL 1 GOLDEN SCENARIOS UNCHANGED` (`ev/golden_config_flow.log`); `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/` are untouched.
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only 94b29e25578a916950e934e108498efac0b157bb`: `claims hygiene: 94b29e25578a916950e934e108498efac0b157bb ok` (`ev/env_drift_claims.log`; `--all` timed out locally past 600s and passed on CI `151404253226`).
  - `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base 94b29e25578a916950e934e108498efac0b157bb`: `481 unpinned site(s) of 9443 candidate sites, 481 at the ratchet base`, `0 new unpinned site(s)`, `PIN KILLED: nothing to pin` (`ev/mutation_pin_check.log`). Ledger diff removes/renames 13 old pins (`9` deleted + `4` renamed) and adds 2 pins (`_registry_step.step.BOOLOP.091bca65`, `_thermal_save.RETURN_DEL.ea091643`). Note: `mutation_table.py` does not define `--check`; `--pin-killed --base 94b29e25578a916950e934e108498efac0b157bb` verifies the pin inventory.
- **Hand-mutation kills (`ev/hand_mutants.log`, each restored with `git diff --quiet`)**:
  1. `M1` (`_thermal_save`: drop `or _silent_floor_errors(flat, stored, CONF_HEAT_PUMP_MIN_POWER)` for `#4276`): KILLED (`rc=1`, `1 of 902 checks FAILED`: `declaring on/off at a 3.0 kW floor with a kept 0.6 silent schedule is refused on the floor (R11-D12-clamped-floor)`).
  2. `M2` (`_registry_save`: drop `or cop_entity_needs_power(cleaned, stored)` for `#4175`): KILLED (`rc=1`, `1 of 902 checks FAILED`: `a COP sensor without a power meter or a heat counter is refused and saves nothing; saved beside a power meter it saves (null control)`).
  3. `M3` (`_SAVES`: swap `"thermal_model_zones": _thermal_save` to `_registry_save`): KILLED (`rc=1`, `2 of 902 checks FAILED`: `editing a derived zone value on the zones page disarms the questionnaire` and `a part-load derate past its band's limit refuses the zones page's save`).

## Findings

- Residual BLAS/CPU sensitivity in `tests/features_model.py` (`R11-NIGHTLY-COLD-RANK P1`, outside this PR's diff): CI attempt 1 (`151367612462`) and local `OPENBLAS_CORETYPE=Haswell` failed 2 of 185 (`max |priced - published coil read| 1.1728 K`) while `SkylakeX` exited 132 (no AVX-512 on VM); CI rerun `49203581795` attempt 2 (`151404251720`) and local `OPENBLAS_CORETYPE=Sandybridge` passed (`ALL 185 FEATURE CHECKS (MODEL SEAM) PASSED`, `ev/features_model_kernels.log`). Carry: dismissed: pre-existing S0 BLAS/CPU sensitivity in features_model.py (R11-NIGHTLY-COLD-RANK P1), outside PR #4271's config_flow.py diff and green on CI rerun 49203581795

## Notes

- Note: body: Round 4; PR body still quotes Round 3 `c1daf7ef55` figures (`887`/`892` checks, pre-`#4276` line numbers) and omits historical `owed-reds` explanations for `063f4eb3b4` (`tests / fast (3.14, 4/4)` `structure.py` `class_excess_loc 16668 > 16665` merge artifact repaired in `75cd275576`, plus non-owed `governance / instrument-self-tests` `_fold_worker` error from `origin/main`), `61ede6e50a`/`d311437d7f` (`tests / fast (3.14, 3/4)` `features_plan.py` T3 inherited `origin/main` red fixed in `8c5fbb23a1`), and `ca32615179` attempt 1 (`tests / fast (3.14, 4/4)` S0 flake). Also `## Red checks` states `tests / closures` is not in `merge_train.py owed-reds` whereas `merge_train.py owed-reds` includes `tests / closures` (`ev/owed_reds.log`; both `7ed74a6f79` reds remain answered). Refresh body figures and `## Red checks` when resolving the `902112c32f` conflict. Carry: dismissed: paperwork only (C5), refreshed on the next push after resolving origin/main conflict
- Step 10 forward-carry: `## Forward-carry: none`; Step 16: not an actuator write.

RESULT head=ca326151799d1ecdaf9e3f38131cd08567f4fc95
RESULT origin_main=902112c32f1ebd9b84a54a05c9a55e7e696036a1
RESULT merge_tree_rc=1
RESULT mergeable=CONFLICTING
RESULT classify_verdict_rc=1
RESULT config_flow_steps_passed=902/902
RESULT hand_mutants_killed=3/3
RESULT new_unpinned_sites=0
RESULT class_excess_loc=16615
RESULT module_excess_loc=21525
