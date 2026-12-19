R11-AI-SETUP-ASSISTANT, part 1 of the approved design (design.md at c2f7dd7b69, decision 0014; `Design review: approve` at design-verdict 4ff78a55a0): the **page save table**, the half of part 1 that the rest of the feature builds on. The options flow assembled each page's save at its call site from `_page`'s `clear`, `check` and `finish` keywords, with the two thermal pages and the building questionnaire carrying their own copies of the submit path, so no caller could run one page's save without writing it. Every page's save is now one row of `_SAVES` in `config_flow.py`: `_registry_save` (sequence a, the page's check and finish bound by `partial`), `_thermal_save` (sequence b, the preset disarm its last act) and `_preset_save` (sequence c). Each judges and shapes a submit and never writes; `HeatPumpOptimizerOptionsFlow._page(step_id, user_input, *, placeholders=None)` runs the page's row and hands the result to `_save_or_menu`, which stays the only option writer. `modbus_prefill` keeps its own sequence (d), as the design states. The assistant's review (part 2) calls these rows; this pull request has no user-visible surface.

`_clear_absent` now runs on every registry page: it nulls only the page's own `_STORED` rows, and the three pages that passed `clear=False` (`grid`, `grid_connection`, `learning`) declare none (read from `_OPTION_FIELDS`), so their saves are unchanged. Pages that were `_page` alone are `_registry_step` rows, which now take the page's placeholder function.

Alternatives that lost: keeping the keywords and adding a schema override to `_page` (design revision 1, which ran a page's check and none of its finish, clear or disarm); the table as a class attribute (its bare-name references hide the check methods and the building finish from `dead_methods`, measured 0 -> 11 by `tests/structure.py`); per-page step methods with the placeholders inline (`async_step_grid` and `async_step_grid_fees` became one shape, archscore `shape_copies` 29 -> 31).

**Split.** The rest of part 1 (the suggestible mark on `_F`, `assistant.py` with catalog, shape guard, brief path table and parser, `tests/assistant.py`) has no production reader until part 2's actions call it. `tests/structure.py` counts every top-level def that no load in the integration reaches in `dead_top_level_symbols` (budget 0): a one-function probe module beside `config_flow.py` read `dead_top_level_symbols=1`, the same tree without it 0. So the core lands with part 2's first caller, where it is live, unless the orchestrator rules a raise; this head stops at the table, which the review needs first. The design's own carries (the `DiagnosisReport` path-table entries, the cited token and model-size estimates, `archscore.private_cross_module` on the mixins) bind those later parts unchanged.

The ledger loses the 13 `killed_by` pins of `config_flow.py` sites the table removed (`_try_thermal_model_save`, `_thermal_model_page`, the old `_page` guard, the step bodies now `_registry_step` rows): `prepr.sh` step 6d predicted each as a STALE PIN this diff stales.

## Head

`e21fbded2d545b0807091e02905be58dfde29919` merges the authored code head `2725b515eff9ed25ad5680163d7bd97ab27f1626` and then merges origin/main `902112c32f` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`2725b515eff9ed25ad5680163d7bd97ab27f1626` merges origin/main `902112c32f` (#4273) into PR #4271's live head `ca326151799d1ecdaf9e3f38131cd08567f4fc95`, resolving the single conflicted hunk in `custom_components/heatpump_optimizer/config_flow.py` (`HeatPumpOptimizerOptionsFlow._plumbing_errors` docstring) while preserving both sides completely. Measured at origin/main `902112c32f`, 2026-12-14T06:45Z.

`ca326151799d1ecdaf9e3f38131cd08567f4fc95` merges the authored code head `2045f15fa358bc481931e15ac1db21819663217f` and then merges origin/main `94b29e2557` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`f986969e58a4b0b0d9e3ea23f49...` merges the authored code head `2045f15fa358bc481931e15ac1db21819663217f` and then merges origin/main `94b29e2557` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`61ede6e50a8a1f009b4e57c82490a957ba6d2c3e` merges the authored code head `c1daf7ef55343db15a236e0467a434faaaa1ad5d` and then merges origin/main `e5dc864180` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`c1daf7ef55343db15a236e0467a434faaaa1ad5d` merges origin/main `849b45b799` (#4277, over #4175's `98f4f5e892`) into the live PR head `19b2f37fdb02e9126bdf6c87105aa2fd411ac522`, confirmed by the pull-request API at the start of this merge (`mergeable_state` `dirty`). The reviewed change is unchanged; the only hand-made line is the resolution below. Measured at origin/main `849b45b799`, 2026-12-13T15:40Z. Line numbers in `## Mutation proof` are measured at this head.

## Merge resolution

- `2725b515ef` (`origin/main` `902112c32f`, #4273):
  - `custom_components/heatpump_optimizer/config_flow.py`: single conflicted hunk in `HeatPumpOptimizerOptionsFlow._plumbing_errors` docstring; kept both `origin/main` (#4273: `and the hybrid source's layout (D7)`) and `#4271` (`ca32615179`: `_command_valve_target` explanation), alongside auto-merged `if refused := hy.refusal(merged): errors[CONF_HYBRID_SOURCE_ENABLED] = refused` (#4273), the 8 `_OPTION_FIELDS` `hybrid` rows (#4273), `_ABSENT_IS_NOT_DEFAULT` (#4273), `_building_finish(cleaned, merged, stored)` (#4271), `_SAVES`, `_registry_save`, `_thermal_save`, `_preset_save`, `_clear_absent`, `_registry_step`, and `_page` (#4271).
  - `tests/structure_budgets.json`: resolved by `ledgermerge` (`class_excess_loc` 16625, `module_excess_loc` 21581; vs `origin/main`'s 16765 and 21648, no budget raise), which `python3 tests/structure.py` measures exactly (`STRUCTURE RATCHET PASSED`).
  - `tests/golden/claimed_drift.txt`: resolved by `claimnotes` to match `origin/main` (`claims-for: v10.4.6` plus #4273's `config_flow` claim; `tests/env_drift.py --claims-only origin/main` passes with zero inherited claims).
  - `tests/config_flow_steps.py`: auto-merged (#4273's hybrid seed / predicate pair + #4271's `page_save_table` and recovery checks).
- `custom_components/heatpump_optimizer/config_flow.py`, the one conflicted hunk, in `HeatPumpOptimizerOptionsFlow._page`: main (#4175) appended `or cop_entity_needs_power(cleaned, current)` to the shared refusal chain of the old inline save; this branch had moved that chain into `_registry_save`, the save-table row every registry page runs. Kept this branch's `_page` line (`errors, saved = await _SAVES[step_id](...)`) and added main's refusal to `_registry_save`'s chain as `or cop_entity_needs_power(cleaned, stored)`, with its docstring's "three shared refusals" now "four". On main the refusal ran on every `_page` page and not on the thermal pages (`_try_thermal_model_save`); in the merge it runs on every `_registry_save` row and not on `_thermal_save` or `_preset_save`, the same page set.
- #4175's four new keys are `_OPTION_FIELDS` rows (auto-merged): `heat_pump_cop_entity`, `heat_pump_cop_source`, `heat_pump_cop_sees_dhw` on `entities_metering`, whose `_SAVES` row is `_registry_save` with `_metering_errors`; `cop_learning_enabled` on `thermal_model`, whose row is `_thermal_save`. Both rows save the flattened submit, so each key is saved as main saves it.
- `tests/structure_budgets.json`: resolved by the ledger driver (`class_excess_loc` 16642, `module_excess_loc` 21514), which `python3 tests/structure.py` measures exactly at this head.
- `tests/config_flow_steps.py`: auto-merged (main's COP-refusal check, this branch's `page_save_table`).

`80cc72b965c4f4071fcdb78cdcc8b00d078b267c` merges the authored code head `4e1bb9b6655d0397e91900643f92b6bf390589d9`.

`00972bc97099d8a1f009b4e57c82490a957ba6d2c3e` merges the authored code head `4e1bb9b6655d0397e91900643f92b6bf390589d9` and then merges origin/main `31acef601d` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`75cd2755768c7185ccc28f327656ca206cde2d20` is the repair of the round-1 block (`Fix review: blocked 7ed74a6f mutation-vacuous`, nonce 5cf82c2b). It descends from the live PR head `b783d212ecd7264d53eb9953b9c37e455fa979c3` (the `github-actions` "ci: pin killed mutants" commit over the reviewed `7ed74a6f79430dd70320a05602a2d8526336c9c8`), confirmed by the pull-request API at the start of this repair, through three commits:

- `7c4d443bbe` merges origin/main `5c7dbfa97d` (v10.4.5), because the pull request read `DIRTY`. The installed claimnotes and ledger drivers resolved it. `git merge-tree --write-tree origin/main b783d212ec` exit 0. No production line of this PR changed. `config_flow.py` moved down one line, so every line number below is measured at this head.
- `e86a7e9c61` adds the three killing checks to `tests/config_flow_steps.py`, and renames the test-local helper `_thermal_save` in `tests/entities.py` to `_expert_page_posted_save`. That clears `closure.py no-copies` COPY-CLAIMED against production's `config_flow._thermal_save`. Production is untouched.
- `75cd275576` re-records `class_excess_loc` (see `## Figures`).

Measured at origin/main `5c7dbfa97d`, 2026-12-13T09:35Z.

## Mutation proof

The block's three survivors, each run by hand against `tests/config_flow_steps.py` and `tests/entities.py` (`PYTHONPATH=tests/hastub`; driver: replace the line, run the script, restore it):

- `config_flow.py:4060` `_SAVES["thermal_model_zones"]` from `_thermal_save` to `_registry_save`: KILLED by tests/config_flow_steps.py, failing on `editing a derived zone value on the zones page disarms the questionnaire` (options keep `building_preset_enabled: True`) and on `a part-load derate past its band's limit refuses the zones page's save` (errors None, the derate stored). tests/entities.py: rc 0, survived (it drives `async_step_thermal_model` only).
- `config_flow.py:3815` `_building_finish` with `stored` replaced by `{}`: KILLED by tests/config_flow_steps.py, failing on `a kept combi type keeps its edited numbers; a changed one writes its preset (#3225)`. It saved `external_station` as (0.75, 0.0) over the typed (0.6, 12.0), and `internal_coil` as the typed (0.6, 12.0) over its preset. tests/entities.py: rc 0, survived (no building-page combi submit there).
- `config_flow.py:3815` `_building_finish` skipping `_building_wood_flag` (`return _combi_preset_fill(cleaned, stored)`): KILLED by tests/config_flow_steps.py, failing on `emptying the probe that rendered the wood block saves the block on as the explicit flag` (options carry no `wood_furnace_enabled`). tests/entities.py: rc 1, killed; the failing check is not isolated, because the driver's FAIL list was capped at the script's `aN:` self-test control lines (which the green run also prints).

The same script at the head reads `ALL 887 checks PASSED` (rc 0), so each check is green unmutated. Each kill fails on the line the mutant changes, for the reason the check states. None of them re-implements the pre-fill, the inference or the refusal: the expected numbers are `const.COMBI_TANK_PRESETS`, and the refusal is a derate of 1.0 against a limit `band / (band + p_max)` that stays below 1.

The fix's own reverts, `python3 tools/audit/seat/mutant_run.py --probe --diff 849b45b799...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py'` at `c1daf7ef55` (the lines the vacuous probe draws):

- PROOF custom_components/heatpump_optimizer/config_flow.py:3402 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3412 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3735 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3737 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3824 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit

The 3824 revert dies because `self` does not exist in a staticmethod, not for the reason the fix states. The behavioural kills of that line are the two hand mutants above.

The merge's own mutants, by hand at `c1daf7ef55` (replace the line, run the script, restore it; `PYTHONPATH=tests/hastub`):

- `_registry_save` without `or cop_entity_needs_power(cleaned, stored)`: KILLED by tests/config_flow_steps.py, `1 of 892 checks FAILED`, on `a COP sensor without a power meter or a heat counter is refused and saves nothing; saved beside a power meter it saves (null control)` (`errors=None`, the COP sensor saved).
- `_OPTION_FIELDS` without the `thermal_model` `CONF_COP_LEARNING_ENABLED` row: tests/config_flow_steps.py rc 0 and tests/features_inputs.py rc 0 (survived there); KILLED by `GOLDEN_MODE=drift python3 tests/golden.py`, rc 1, on `config_flow._seed.cop_learning_enabled: present on one side only`. The row and its golden are main's, unchanged by this merge.

`python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`, `0 new unpinned site(s)`.

## Null control

The head's `tests/config_flow_steps.py` on the base's `config_flow.py` stops at `AttributeError: module 'heatpump_optimizer.config_flow' has no attribute '_SAVES'`: the base has no table. At the head the script reads `ALL 887 checks PASSED`. That is 875 at the base, plus the six of `page_save_table`, plus this repair's six: the zones disarm, the zones refusal and its recovery, the combi pre-fill, the wood flag, and one `_recovery` row counted by `recover`. `tests/golden/config_flow.json` is byte-identical (no golden file in `git diff --stat cf026a6036...HEAD`), and `GOLDEN_MODE=drift python3 tests/golden.py` is green (`NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, rc 0): no page's schema moved.

D12 (designer.md step 5; the design's null control 2, part 1 alone): the change reaches every options page and no plant axis; each page's save is driven by the existing walkers (`RESULT options_steps_covered=25/25 pages`), the wood flag and combi fill through `building` (now read back from the saved options), the disarm through `thermal_model` and `thermal_model_zones`, the derive through `building_preset`, the entity clear through every `_STORED` page. Installs not using any new key: none exists, nothing stored changes.

## Figures

At `2725b515ef`, origin/main `902112c32f`, 2026-12-14T06:45Z:

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc` 16625 <= 16625, `module_excess_loc` 21581 <= 21581, every budget equal to what it measures; below origin/main's 16765 and 21648, no raise).
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 908 checks PASSED` (`options_steps_covered=25/25 pages`), rc 0.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 104 FEATURE CHECKS (inputs) PASSED`, rc 0.
- `GOLDEN_MODE=strict PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow`: `ALL 1 GOLDEN SCENARIOS UNCHANGED`, rc 0.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`, rc 0.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED`, rc 0.
- `python3 tests/comment_ratchet.py --base origin/main`: `RESULT base=902112c32f1e files=229 long_units_base=2262 long_units_head=2262`, `comment_ratchet: OK`, rc 0.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`: `475 unpinned site(s) of 9469 candidate sites, 475 at the ratchet base 902112c32f1ebd9b84a54a05c9a55e7e696036a1`, `PIN KILLED: nothing to pin` (`0 new unpinned site(s)`), rc 0.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 902112c32f1e`, rc 0.

Earlier at `c1daf7ef55`, origin/main `849b45b799`, 2026-12-13T15:40Z:

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, every budget equal to what it measures. Against origin/main's `tests/structure_budgets.json`: `class_excess_loc` 16778 -> 16642, `module_excess_loc` 21581 -> 21514, every other metric equal (`diff <(git show origin/main:tests/structure_budgets.json) tests/structure_budgets.json` prints only those two lines and `recorded_at`). No raise.
- `python3 tests/closure.py select --diff origin/main`: `MODE: SCOPED -- 19 script(s) run, 22 scoped out`. Each of the 19, `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`, rc 0: arch_score_head, block_duty, boost_duration, config_flow_steps (`ALL 892 checks PASSED`), deployment_shape, doc_claims (`ALL 473 checks PASSED`, the 40-word comment ratchet), entities (`ALL 3084 ENTITY CHECKS PASSED`), env_drift, features, features_actuation, features_model, features_plan, features_surface, finite_boundary, golden (`NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`), harness_headers, manual_plan, structure, typing_ruler.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`, rc 0.
- vacuous probe (`proto/vacuous-probe`, `--head HEAD --base 849b45b799 --body BODY.md`): `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (5 line revert(s), 0 hand-owed)`. With the previous body's proof lines (measured before main's +9 lines) it read rule C 5, the control.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md`: `PRE-PR: c1daf7ef55343db15a236e0467a434faaaa1ad5d ... rc=0`.
- `python3 tests/env_drift.py --all`: `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56 committed fixture(s)`, rc 0.
- `python3 tools/audit/seat/merge_train.py classify c1daf7ef55 --pr 4271`: `WAIT HEAD pending: gate red: none` (no INTRODUCED; the head is not yet on the pull request).
- `python3 tests/closure.py check`: not run (needs a closures recording only the closures lane writes; see `## Friction`).
- `python3 tools/audit/archscore/score.py --diff`: not re-taken; the merge adds one refusal call to `_registry_save` that main's `_page` already made, and production is otherwise main's or the reviewed head's.

## Red checks

- `tests / fast (3.14, 4/4)` attempt 1 at `ca32615179` (run `49203581795`, job `151367612462`): failed `tests/features_model.py` (`2 of 185 FEATURE CHECKS (MODEL SEAM) FAILED`: `_co_optimize` wood/DHW coil temp and draw checks, max |priced - published coil read| 1.1728 K, max |credited - applied| 0.009930 kW); attempt 2 passed on the same commit, unrelated to `config_flow.py`. Cheaper detector: none (solver noise on `main`'s `_co_optimize`, passed on re-run). Earlier `tests / fast (3.14, 4/4)` at `063f4eb3b4` failed `tests/structure.py` (`class_excess_loc 16668 > 16665`, repaired by `75cd275576`, `tests/structure.py` passes at `2725b515ef`).
- `tests / fast (3.14, 3/4)` at `61ede6e50a` and `d311437d7f`: failed `tests/features_plan.py` (`T3` self-pricing loop non-convergence, cleared by `ca32615179`, unrelated to `config_flow.py`).
- `governance / instrument-self-tests` at `063f4eb3b4` (job `151032543045`): failed `wrapper` / `record` self-tests on `063f4eb3b4`, passed at `ca32615179`.
- `tests / mutation` at 7ed74a6f79: red by construction on the 6 `ADDED UNPINNED` sites under `## Unpinned sites`. mutation-autofix pinned them in b783d212ec, and `tests/mutation_table.py --pin-killed --base origin/main` at this head reads `0 new unpinned site(s)`. Cheaper detector: none. The pins come from the lane's own mutant run, which is that check, so the red is its designed state before the autofix and not a defect.
- `tests / closures` at 7ed74a6f79: `closure.py no-copies` COPY-CLAIMED (`tests/entities.py` defined `_thermal_save`), cleared by the rename in `e86a7e9c61`. It is not in `merge_train.py owed-reds`, so it is named and not answered.

## Forward-carry

none

## Friction

- `gate-scoping`: `cost`: `python3 tests/closure.py check` needs `--in-dir` holding a closures recording, which only the closures lane writes, so it was not run here; prepr ran with `PREPR_SKIP_CLOSURES=1` and the CI closures lane covers it. Carry: dismissed: the brief's own skip, by the owner's ruling (triage s6-batch194 P616)
- `ratchet-budgets`: `unenforced`: the ledger merge driver wrote a summed `class_excess_loc` (16665) that the merged tree does not measure (16668), because both sides shrank the same class; re-recorded in 75cd275576. Carry: dismissed: a one-off merge artifact, below both parents

## Unpinned sites

- `custom_components/heatpump_optimizer/config_flow.py:2648 RETURN_DEL` (`_registry_save`'s accepting return): pinned by `mutation-autofix` after the push.
- `custom_components/heatpump_optimizer/config_flow.py:2660 RETURN_DEL` (`_thermal_save`'s accepting return): pinned by `mutation-autofix` after the push.
- `custom_components/heatpump_optimizer/config_flow.py:2667 GUARD_OFF` (`_preset_save`'s switch; the PROOF above kills it): pinned by `mutation-autofix` after the push.
- `custom_components/heatpump_optimizer/config_flow.py:2669 RETURN_DEL` (`_preset_save`'s return): pinned by `mutation-autofix` after the push.
- `custom_components/heatpump_optimizer/config_flow.py:3402 BOOLOP` (`_registry_step`'s placeholders): pinned by `mutation-autofix` after the push.
- `custom_components/heatpump_optimizer/config_flow.py:3814 RETURN_DEL` (`_building_finish`'s return): pinned by `mutation-autofix` after the push.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
