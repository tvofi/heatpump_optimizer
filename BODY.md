R11-AI-SETUP-ASSISTANT, part 1 of the approved design (design.md at c2f7dd7b69, decision 0014; `Design review: approve` at design-verdict 4ff78a55a0): the **page save table**, the half of part 1 that the rest of the feature builds on. The options flow assembled each page's save at its call site from `_page`'s `clear`, `check` and `finish` keywords, with the two thermal pages and the building questionnaire carrying their own copies of the submit path, so no caller could run one page's save without writing it. Every page's save is now one row of `_SAVES` in `config_flow.py`: `_registry_save` (sequence a, the page's check and finish bound by `partial`), `_thermal_save` (sequence b, the preset disarm its last act) and `_preset_save` (sequence c). Each judges and shapes a submit and never writes; `HeatPumpOptimizerOptionsFlow._page(step_id, user_input, *, placeholders=None)` runs the page's row and hands the result to `_save_or_menu`, which stays the only option writer. `modbus_prefill` keeps its own sequence (d), as the design states. The assistant's review (part 2) calls these rows; this pull request has no user-visible surface.

`_clear_absent` now runs on every registry page: it nulls only the page's own `_STORED` rows, and the three pages that passed `clear=False` (`grid`, `grid_connection`, `learning`) declare none (read from `_OPTION_FIELDS`), so their saves are unchanged. Pages that were `_page` alone are `_registry_step` rows, which now take the page's placeholder function.

Alternatives that lost: keeping the keywords and adding a schema override to `_page` (design revision 1, which ran a page's check and none of its finish, clear or disarm); the table as a class attribute (its bare-name references hide the check methods and the building finish from `dead_methods`, measured 0 -> 11 by `tests/structure.py`); per-page step methods with the placeholders inline (`async_step_grid` and `async_step_grid_fees` became one shape, archscore `shape_copies` 29 -> 31).

**Split.** The rest of part 1 (the suggestible mark on `_F`, `assistant.py` with catalog, shape guard, brief path table and parser, `tests/assistant.py`) has no production reader until part 2's actions call it. `tests/structure.py` counts every top-level def that no load in the integration reaches in `dead_top_level_symbols` (budget 0): a one-function probe module beside `config_flow.py` read `dead_top_level_symbols=1`, the same tree without it 0. So the core lands with part 2's first caller, where it is live, unless the orchestrator rules a raise; this head stops at the table, which the review needs first. The design's own carries (the `DiagnosisReport` path-table entries, the cited token and model-size estimates, `archscore.private_cross_module` on the mixins) bind those later parts unchanged.

The ledger loses the 13 `killed_by` pins of `config_flow.py` sites the table removed (`_try_thermal_model_save`, `_thermal_model_page`, the old `_page` guard, the step bodies now `_registry_step` rows): `prepr.sh` step 6d predicted each as a STALE PIN this diff stales.

## Head

7458ebec41a9a535090f5758935cdee44cdedafb, on `origin/main` cf026a6036 (the predecessor R11-OUTSIDE-SETTINGS-FIND merged as #4256).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff cf026a6036...HEAD --mutant '<m>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py'`. The fix's own reverts, at 6089b4e8d8, whose production tree the head 7458ebec41 keeps byte-identical (each line the vacuous probe draws as a LINE_REVERT):

- PROOF custom_components/heatpump_optimizer/config_flow.py:3392 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit (`_registry_step` taking a check again)
- PROOF custom_components/heatpump_optimizer/config_flow.py:3402 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit (the step passing `clear` and `check` to `_page`)
- PROOF custom_components/heatpump_optimizer/config_flow.py:3725 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3727 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/config_flow.py:3814 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit (`_building_finish` back to the stored config read off the flow)

The sequences' own lines, at 1c9ece2e5b (unchanged at the head):

- PROOF custom_components/heatpump_optimizer/config_flow.py:2659 CALL_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit (the thermal sequence's preset disarm)
- PROOF custom_components/heatpump_optimizer/config_flow.py:2667 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit (the questionnaire derives only when switched on)
- PROOF custom_components/heatpump_optimizer/config_flow.py:3517 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit (`_page` running the page's row)

## Null control

The head's `tests/config_flow_steps.py` on the base's `config_flow.py` stops at `AttributeError: module 'heatpump_optimizer.config_flow' has no attribute '_SAVES'`: the base has no table. At the head the script reads `ALL 881 checks PASSED` (875 at the base, plus the six of `page_save_table`). `tests/golden/config_flow.json` is byte-identical (no golden file in `git diff --stat cf026a6036...HEAD`), and `GOLDEN_MODE=drift python3 tests/golden.py` is green: no page's schema moved.

D12 (designer.md step 5; the design's null control 2, part 1 alone): the change reaches every options page and no plant axis; each page's save is driven by the existing walkers (`RESULT options_steps_covered=25/25 pages`), the wood flag and combi fill through `building`, the disarm through `thermal_model`, the derive through `building_preset`, the entity clear through every `_STORED` page. Installs not using any new key: none exists, nothing stored changes.

## Figures

- `python3 tests/structure.py`: class_excess_loc 16825 -> 16689 and module_excess_loc 21533 -> 21466, re-recorded in the two commits; every other metric unchanged.
- `python3 tools/audit/archscore/score.py --diff cf026a6036`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 881 checks PASSED`.
- `python3 tests/closure.py select --diff cf026a6036`: `MODE: SCOPED -- 19 script(s) run, 22 scoped out`; at 6089b4e8d8 (production identical at the head) `arch_score_head`, `block_duty`, `boost_duration`, `config_flow_steps`, `deployment_shape`, `doc_claims`, `entities` and `env_drift` exit 0 under `PYTHONPATH=tests/hastub`, and `GOLDEN_MODE=drift python3 tests/golden.py` at the head prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`; the `features*`, `finite_boundary`, `harness_headers`, `manual_plan` and `typing_ruler` runs are left to CI.

Architecture score: dS +0.0000 NULL (shape_copies 29 at both ends after the placeholder fold).

## Red checks

- `tests / mutation` at 7458ebec41: red by construction on the 6 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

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
