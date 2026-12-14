R11-AI-SETUP-ASSISTANT, part 1 of the approved design (design.md at c2f7dd7b69, decision 0014; `Design review: approve` at design-verdict 4ff78a55a0): the **page save table**, the half of part 1 that the rest of the feature builds on. The options flow assembled each page's save at its call site from `_page`'s `clear`, `check` and `finish` keywords, with the two thermal pages and the building questionnaire carrying their own copies of the submit path, so no caller could run one page's save without writing it. Every page's save is now one row of `_SAVES` in `config_flow.py`: `_registry_save` (sequence a, the page's check and finish bound by `partial`), `_thermal_save` (sequence b, the preset disarm its last act) and `_preset_save` (sequence c). Each judges and shapes a submit and never writes; `HeatPumpOptimizerOptionsFlow._page(step_id, user_input, *, placeholders=None)` runs the page's row and hands the result to `_save_or_menu`, which stays the only option writer. `modbus_prefill` keeps its own sequence (d), as the design states. The assistant's review (part 2) calls these rows; this pull request has no user-visible surface.

`_clear_absent` now runs on every registry page: it nulls only the page's own `_STORED` rows, and the three pages that passed `clear=False` (`grid`, `grid_connection`, `learning`) declare none (read from `_OPTION_FIELDS`), so their saves are unchanged. Pages that were `_page` alone are `_registry_step` rows, which now take the page's placeholder function.

Alternatives that lost: keeping the keywords and adding a schema override to `_page` (design revision 1, which ran a page's check and none of its finish, clear or disarm); the table as a class attribute (its bare-name references hide the check methods and the building finish from `dead_methods`, measured 0 -> 11 by `tests/structure.py`); per-page step methods with the placeholders inline (`async_step_grid` and `async_step_grid_fees` became one shape, archscore `shape_copies` 29 -> 31).

**Split.** The rest of part 1 (the suggestible mark on `_F`, `assistant.py` with catalog, shape guard, brief path table and parser, `tests/assistant.py`) has no production reader until part 2's actions call it. `tests/structure.py` counts every top-level def that no load in the integration reaches in `dead_top_level_symbols` (budget 0): a one-function probe module beside `config_flow.py` read `dead_top_level_symbols=1`, the same tree without it 0. So the core lands with part 2's first caller, where it is live, unless the orchestrator rules a raise; this head stops at the table, which the review needs first. The design's own carries (the `DiagnosisReport` path-table entries, the cited token and model-size estimates, `archscore.private_cross_module` on the mixins) bind those later parts unchanged.

The ledger loses the 13 `killed_by` pins of `config_flow.py` sites the table removed (`_try_thermal_model_save`, `_thermal_model_page`, the old `_page` guard, the step bodies now `_registry_step` rows): `prepr.sh` step 6d predicted each as a STALE PIN this diff stales.

## Head

`2045f15fa358bc481931e15ac1db21819663217f` merges origin/main `94b29e25578a916950e934e108498efac0b157bb` (v10.4.6, including #4276) into the live PR head `9bc4d7a47ae4f806b8024c32a7dc934a53977d38`. Measured at origin/main `94b29e25578a916950e934e108498efac0b157bb`, 2026-12-14T02:27Z.

Prior head history:
- `61ede6e50a8a1f009b4e57c82490a957ba6d2c3e` merged `c1daf7ef55343db15a236e0467a434faaaa1ad5d` and origin/main `e5dc864180`; `9bc4d7a47a` merged `4ab5055252`.
- `c1daf7ef55343db15a236e0467a434faaaa1ad5d` merged origin/main `849b45b799` (#4277, over #4175's `98f4f5e892`) into `19b2f37fdb02e9126bdf6c87105aa2fd411ac522`.
- `75cd2755768c7185ccc28f327656ca206cde2d20` repaired the round-1 block (`Fix review: blocked 7ed74a6f mutation-vacuous`, nonce 5cf82c2b) from `b783d212ecd7264d53eb9953b9c37e455fa979c3`.

## Merge resolution

- `custom_components/heatpump_optimizer/config_flow.py`: resolved the one conflicted hunk in `HeatPumpOptimizerOptionsFlow._thermal_model_page` by keeping this branch's delegation to `self._page` / `_SAVES` (removing the old inline `_try_thermal_model_save`) and folding main's #4276 refusal `or _silent_floor_errors(flat, stored, CONF_HEAT_PUMP_MIN_POWER)` into `_thermal_save` (`_SAVES["thermal_model"]` and `_SAVES["thermal_model_zones"]`). #4276's `_silent_schedule_errors`, `_silent_floor_errors`, `_prefill_errors` update, and `_silent_window_errors` (`_SAVES["grid_connection"]`) merged cleanly.
- `tests/config_flow_steps.py`: auto-merged (preserves both #4276's `R11-D12-clamped-floor` checks and #4271's `page_save_table` checks).
- `tests/structure_budgets.json`: `ledger_merge.py` computed `class_excess_loc` 16619 and `module_excess_loc` 21525; moving #4276's 4 lines out of `HeatPumpOptimizerOptionsFlow` into top-level `_thermal_save` reduced `class_excess_loc` by 4 (`16615`), so `python3 tests/structure.py --record` updated `class_excess_loc` to 16615, `module_excess_loc` to 21525, and `recorded_at` to `94b29e25578a916950e934e108498efac0b157bb`.
- `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt`: #4271 claims no golden drift (`git diff $(git merge-base origin/main HEAD)...HEAD` on `9bc4d7a47a` was empty), so both files are byte-identical to `origin/main` (`v10.4.6`).

## Mutation proof

This merge's hand-edited hunk at `2045f15fa358bc481931e15ac1db21819663217f` (by hand: remove `or _silent_floor_errors(flat, stored, CONF_HEAT_PUMP_MIN_POWER)` from `_thermal_save` at `custom_components/heatpump_optimizer/config_flow.py:2677`, run `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`, restore):

- `custom_components/heatpump_optimizer/config_flow.py:2677` (`_thermal_save` without `or _silent_floor_errors(flat, stored, CONF_HEAT_PUMP_MIN_POWER)`): KILLED by `tests/config_flow_steps.py`, `1 of 902 checks FAILED` (`RESULT flow_checks_covered=686/687 checks`, `RESULT step_opt_thermal_model happy=16/16 error_branches=2/3`) on the `R11-D12-clamped-floor` check expecting `errors == {'heat_pump_min_power': 'silent_mode_under_floor'}`. Green unmutated (`ALL 902 checks PASSED`).

Earlier round proofs carried from the authored change (line numbers at `c1daf7ef55` / `75cd275576`, shifted +12 by main's #4276 helpers in `config_flow.py`; current lines at `2045f15fa3` are `2666`, `2682`, `2689`, `2691`, `3424`, `3836`):

- `_SAVES["thermal_model_zones"]` from `_thermal_save` to `_registry_save`: KILLED by `tests/config_flow_steps.py`, failing on `editing a derived zone value on the zones page disarms the questionnaire` and `a part-load derate past its band's limit refuses the zones page's save`.
- `_building_finish` with `stored` replaced by `{}`: KILLED by `tests/config_flow_steps.py`, failing on `a kept combi type keeps its edited numbers; a changed one writes its preset (#3225)`.
- `_building_finish` skipping `_building_wood_flag`: KILLED by `tests/config_flow_steps.py`, failing on `emptying the probe that rendered the wood block saves the block on as the explicit flag`.
- `_registry_save` without `or cop_entity_needs_power(cleaned, stored)`: KILLED by `tests/config_flow_steps.py`, failing on `a COP sensor without a power meter or a heat counter is refused and saves nothing; saved beside a power meter it saves (null control)`.
- `mutant_run.py --probe` `LINE_REVERT` proofs measured at `c1daf7ef55` on `config_flow.py` lines 3402, 3412, 3735, 3737, 3824 (now lines 3414, 3424, 3747, 3749, 3836 at `2045f15fa3`): each killed by `tests/config_flow_steps.py`.

## Null control

At `2045f15fa358bc481931e15ac1db21819663217f`, `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` reads `ALL 902 checks PASSED` (`RESULT options_steps_covered=25/25 pages`), covering all `#4276` `R11-D12-clamped-floor` rows (both `grid_connection` and `thermal_model`, plus `device_prefill` and `_silent_floor_errors` domain rows, including null rows for modulating/auto compressors and no silent schedule) alongside `#4271`'s `page_save_table` checks, zones disarm/refusal, combi pre-fill, and wood flag checks. Running the head's `tests/config_flow_steps.py` against `origin/main` stops at `AttributeError: module 'heatpump_optimizer.config_flow' has no attribute '_SAVES'` (measured at `75cd275576`; `origin/main` still has no `_SAVES`).

D12 (designer.md step 5; the design's null control 2, part 1 alone): the change reaches every options page and no plant axis; each page's save is driven by the existing walkers (`RESULT options_steps_covered=25/25 pages`), the wood flag and combi fill through `building`, the disarm and `#4276` silent-floor guard through `thermal_model` and `thermal_model_zones`, the derive through `building_preset`, the entity clear through every `_STORED` page. Installs not using any new key: none exists, nothing stored changes.

## Figures

At `2045f15fa358bc481931e15ac1db21819663217f`, origin/main `94b29e25578a916950e934e108498efac0b157bb`, 2026-12-14T02:27Z (fast-verified merge-main pass):

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, every budget equal to what it measures. Against origin/main's `tests/structure_budgets.json`: `class_excess_loc` 16755 -> 16615, `module_excess_loc` 21592 -> 21525, `recorded_at` `94b29e25578a916950e934e108498efac0b157bb`, every other metric equal (`git diff origin/main -- tests/structure_budgets.json` changes only those three fields). No raise.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`: `claims hygiene: 94b29e25578a916950e934e108498efac0b157bb ok`. `git diff origin/main -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` is empty (byte-identical to `origin/main`).
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 902 checks PASSED` (`RESULT flow_checks_covered=687/687 checks`, `RESULT options_steps_covered=25/25 pages`, `RESULT unrecovered_flow_error_triples=0`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 94b29e25578a (a data-file read is not seen)`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh`: `PRE-PR: 2045f15fa358bc481931e15ac1db21819663217f ... rc=0`.
- `tests/run.sh`, `tests/stress.py`, `tests/env_drift.py --all`, `tests/closure.py check`, `tools/audit/archscore/score.py --diff`: not run on this merge commit (fast-verified merge-main pass; CI scoped gate covers the remaining closure).

## Red checks

- `tests / mutation` at 7ed74a6f79: red by construction on the 6 `ADDED UNPINNED` sites under `## Unpinned sites`. mutation-autofix pinned them in b783d212ec, and `ci_predict.py --base origin/main` at `2045f15fa3` predicts 0 `ADDED UNPINNED` sites. Cheaper detector: none. The pins come from the lane's own mutant run, which is that check, so the red is its designed state before the autofix and not a defect.
- `tests / closures` at 7ed74a6f79: `closure.py no-copies` COPY-CLAIMED (`tests/entities.py` defined `_thermal_save`), cleared by the rename in `e86a7e9c61`. It is not in `merge_train.py owed-reds`, so it is named and not answered.

## Forward-carry

none

## Friction

- `gate-scoping`: `cost`: `python3 tests/closure.py check` needs `--in-dir` holding a closures recording, which only the closures lane writes, so it was not run here; prepr ran with `PREPR_SKIP_CLOSURES=1` and the CI closures lane covers it. Carry: dismissed: the brief's own skip, by the owner's ruling (triage s6-batch194 P616)
- `ratchet-budgets`: `unenforced`: the ledger merge driver wrote a summed `class_excess_loc` (16619) that the merged tree does not measure (16615), because moving #4276's 4 lines into `_thermal_save` placed them outside `HeatPumpOptimizerOptionsFlow`; re-recorded in `2045f15fa3`. Carry: dismissed: a one-off merge artifact, below both parents

## Unpinned sites

- `custom_components/heatpump_optimizer/config_flow.py:2666 RETURN_DEL` (`_registry_save`'s accepting return): pinned by `mutation-autofix` after the push (b783d212ec).
- `custom_components/heatpump_optimizer/config_flow.py:2682 RETURN_DEL` (`_thermal_save`'s accepting return): pinned by `mutation-autofix` after the push (b783d212ec).
- `custom_components/heatpump_optimizer/config_flow.py:2689 GUARD_OFF` (`_preset_save`'s switch): pinned by `mutation-autofix` after the push (b783d212ec).
- `custom_components/heatpump_optimizer/config_flow.py:2691 RETURN_DEL` (`_preset_save`'s return): pinned by `mutation-autofix` after the push (b783d212ec).
- `custom_components/heatpump_optimizer/config_flow.py:3424 BOOLOP` (`_registry_step`'s placeholders): pinned by `mutation-autofix` after the push (b783d212ec).
- `custom_components/heatpump_optimizer/config_flow.py:3836 RETURN_DEL` (`_building_finish`'s return): pinned by `mutation-autofix` after the push (b783d212ec).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
