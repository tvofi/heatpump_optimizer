R11-AI-SETUP-ASSISTANT, part 1 of the approved design (design.md at c2f7dd7b69, decision 0014; `Design review: approve` at design-verdict 4ff78a55a0): the **page save table**, the half of part 1 that the rest of the feature builds on. The options flow assembled each page's save at its call site from `_page`'s `clear`, `check` and `finish` keywords, with the two thermal pages and the building questionnaire carrying their own copies of the submit path, so no caller could run one page's save without writing it. Every page's save is now one row of `_SAVES` in `config_flow.py`: `_registry_save` (sequence a, the page's check and finish bound by `partial`), `_thermal_save` (sequence b, the preset disarm its last act) and `_preset_save` (sequence c). Each judges and shapes a submit and never writes; `HeatPumpOptimizerOptionsFlow._page(step_id, user_input, *, placeholders=None)` runs the page's row and hands the result to `_save_or_menu`, which stays the only option writer. `modbus_prefill` keeps its own sequence (d), as the design states. The assistant's review (part 2) calls these rows; this pull request has no user-visible surface.

`_clear_absent` now runs on every registry page: it nulls only the page's own `_STORED` rows, and the three pages that passed `clear=False` (`grid`, `grid_connection`, `learning`) declare none (read from `_OPTION_FIELDS`), so their saves are unchanged. Pages that were `_page` alone are `_registry_step` rows, which now take the page's placeholder function.

Alternatives that lost: keeping the keywords and adding a schema override to `_page` (design revision 1, which ran a page's check and none of its finish, clear or disarm); the table as a class attribute (its bare-name references hide the check methods and the building finish from `dead_methods`, measured 0 -> 11 by `tests/structure.py`); per-page step methods with the placeholders inline (`async_step_grid` and `async_step_grid_fees` became one shape, archscore `shape_copies` 29 -> 31).

**Split.** The rest of part 1 (the suggestible mark on `_F`, `assistant.py` with catalog, shape guard, brief path table and parser, `tests/assistant.py`) has no production reader until part 2's actions call it. `tests/structure.py` counts every top-level def that no load in the integration reaches in `dead_top_level_symbols` (budget 0): a one-function probe module beside `config_flow.py` read `dead_top_level_symbols=1`, the same tree without it 0. So the core lands with part 2's first caller, where it is live, unless the orchestrator rules a raise; this head stops at the table, which the review needs first. The design's own carries (the `DiagnosisReport` path-table entries, the cited token and model-size estimates, `archscore.private_cross_module` on the mixins) bind those later parts unchanged.

The ledger loses the 13 `killed_by` pins of `config_flow.py` sites the table removed (`_try_thermal_model_save`, `_thermal_model_page`, the old `_page` guard, the step bodies now `_registry_step` rows): `prepr.sh` step 6d predicted each as a STALE PIN this diff stales.

## Head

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

The fix's own reverts, `python3 tools/audit/seat/mutant_run.py --probe --diff 5c7dbfa97d...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py'` at this head (the lines the vacuous probe draws):

- PROOF custom_components/heatpump_optimizer/config_flow.py:3393 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3403 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3726 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3728 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3815 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit

The 3815 revert dies because `self` does not exist in a staticmethod, not for the reason the fix states. The behavioural kills of that line are the two hand mutants above.

`python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`, `0 new unpinned site(s)`.

## Null control

The head's `tests/config_flow_steps.py` on the base's `config_flow.py` stops at `AttributeError: module 'heatpump_optimizer.config_flow' has no attribute '_SAVES'`: the base has no table. At the head the script reads `ALL 887 checks PASSED`. That is 875 at the base, plus the six of `page_save_table`, plus this repair's six: the zones disarm, the zones refusal and its recovery, the combi pre-fill, the wood flag, and one `_recovery` row counted by `recover`. `tests/golden/config_flow.json` is byte-identical (no golden file in `git diff --stat cf026a6036...HEAD`), and ``NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, rc 0_MODE=drift python3 tests/golden.py` is green: no page's schema moved.

D12 (designer.md step 5; the design's null control 2, part 1 alone): the change reaches every options page and no plant axis; each page's save is driven by the existing walkers (`RESULT options_steps_covered=25/25 pages`), the wood flag and combi fill through `building` (now read back from the saved options), the disarm through `thermal_model` and `thermal_model_zones`, the derive through `building_preset`, the entity clear through every `_STORED` page. Installs not using any new key: none exists, nothing stored changes.

## Figures

- `python3 tests/structure.py` at this head: rc 0, every budget held. `class_excess_loc` measured 16668 against the 16665 the ledger merge driver wrote. The driver summed both sides' deltas from 16814; measured, origin/main `5c7dbfa97d` reads 16804 and the PR head `b783d212ec` 16675. The merged tree reads below both, and the two reductions overlap by 3 lines. Re-recorded with `--record --allow-regression` and that reason in commit `75cd275576`. Against origin/main the budget falls 16804 -> 16668, and `module_excess_loc` 21524 -> 21457. No raise: this repair adds no production line.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 887 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: rc 0 (its `a3:`/`a4:` FAIL lines are the script's own instrument self-test controls, also present in the green run).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (COPY-CLAIMED at 7ed74a6f79).
- `python3 tests/closure.py select --diff 5c7dbfa97d`: `MODE: SCOPED -- 19 script(s) run, 22 scoped out`.
- `python3 tests/env_drift.py --all`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0.
- ``NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, rc 0_MODE=drift python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, rc 0.
- `python3 tests/doc_claims.py` (the comment ratchet: no test-comment sentence over 40 words): `ALL 473 checks PASSED`, rc 0.
- vacuous probe (`proto/vacuous-probe`, `--head HEAD --base 5c7dbfa97d --body BODY.md`): `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (5 line revert(s), 0 hand-owed)`.
- `python3 tools/audit/archscore/score.py --diff`: unchanged by this repair, which touches no production file (`Architecture score: dS +0.0000 NULL` at 7ed74a6f79).

## Red checks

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

