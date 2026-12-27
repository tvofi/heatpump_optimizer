Fix review: blocked d0eadbba678e4ec26eb88795badd408e18e085e0 metric-gamed: tests/structure.py: commit 65915c84f67f packs imports and folds call/string/dict newlines with identical ASTs across all four modules, lowering module_excess_loc by 10 (hiding +4 over origin/main budget 19719) and class_excess_loc by 5 while breaking pinned EntryConfig.from_mapping.BOOLOP.576e32d5
bus-nonce: d3d65d48

Round: 1 (batch PR #4964; merge base 4d5b96bb01332597d49d4138b425ee278c4b6766; refs/heads/main moved to a833923514053c3890435fe64e87ba8b8599e1ce during review, merge-tree exits 0 at cac72e201415803469341bd2626e389825c81ed0; dev/governance/roles/ unchanged).

## RESULT lines
RESULT head=d0eadbba678e4ec26eb88795badd408e18e085e0
RESULT verdict=blocked class=metric-gamed
RESULT metric_gamed_ast_identical=4/4 modules (config_flow.py, const.py, entry_config.py, optimizer.py)
RESULT module_excess_loc_without_65915c84f67f=19723 budget=19719 delta=+4
RESULT module_excess_loc_head=19713 budget=19713 (earned=-3 from 9ef9a47957, formatting=-10 from 65915c84f67f)
RESULT class_excess_loc_head=15299 (earned=-98 from 9ef9a47957, formatting=-5 from 65915c84f67f)
RESULT planted_module_excess_delta=-3 (identical AST import packing on structure.module_excess)
RESULT guard_pins=659/659 PASS
RESULT closure_no_copies=PASS
RESULT claims_only=PASS
RESULT d6_claims=125 checked, 0 false, 0 stale, 106 defaults, 112 ranges
RESULT n_objective_as_money=0 seams (5/5 added perturbations detected)
RESULT arch_score_ds=+3.7054 IMPROVES (duplication_copies 3 -> 2)
RESULT ci_mutation=failure (267 vs 254 unpinned, 10 entries / 13 mutations)
RESULT ci_nightly_status=failure (scheduled run 52033890447, slow on aa618b5)
RESULT r12_solve_frame_ab_installs=86
RESULT translations_missing=0 extra=0 (6/6 languages)
RESULT protected_files_changed=0

## Blocking finding (fix-review.md step 14, metric-gamed)
Commit `65915c84f67f2ae80e7391d7568ed12ae9401b5a` ("refactor(r12): pay down structure LOC breaches for night_min_offset") does not delete, share, simplify, or move any code. `ast.dump(..., include_attributes=False)` is byte-identical between `618ba99df8` and `65915c84f67f` on all four edited modules:
- `config_flow.py`: `4034 -> 4030` (-4 module LOC; `HeatPumpOptimizerConfigFlow` `686 -> 684`, -2 class LOC) by packing 4 `DEFAULT_*` imports onto 1 line and removing 2 newlines around `vol.Schema(_wizard_fields(...))`
- `const.py`: `2089 -> 2087` (-2 module LOC) by unwrapping parenthesized `CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY`
- `entry_config.py`: `687 -> 684` (-3; `EntryConfig` `313 -> 310`, -3 class LOC) by folding `parsed = {...}` from 5 lines to 2 lines
- `optimizer.py`: `6816 -> 6812` (-4 module LOC) by packing 6 `REASON_*` imports onto 2 lines

Because `MODULE_LOC_LIMIT=2000` and `GOD_CLASS_LOC_LIMIT=300`, `65915c84f67f` lowers `module_excess_loc` by `-10` and `class_excess_loc` by `-5` purely via formatting. Planting the same 4-import packing move on `tests/structure.py:module_excess()` yields an identical AST and lowers `module_excess` from `6` to `3` (`delta: -3`). Removing `65915c84f67f`'s formatting from Batch L leaves `module_excess_loc = 19719 + 7 (618ba99df8) - 3 (9ef9a47957) = 19723`, which is `+4` over `origin/main`'s `19719` budget. As collateral damage, folding `parsed = {...}` broke `tests/mutation_ledger/killed_by/entry_config.py/EntryConfig.from_mapping.BOOLOP.576e32d5.json`, which `62fecd61d359` deleted, adding `entry_config.py:453 BOOLOP` to the unpinned list (even though mutating `and -> or` still raises `KeyError: 'away_presence_entity'`).

Required repair: revert the newline-packing hunks of `65915c84f67f` (restoring pin `576e32d5`) and either pay the real `+4` `module_excess_loc` and `EntryConfig`/`HeatPumpOptimizerConfigFlow` LOC via a structural simplification/removal or follow the budget-raise path with explicit justification.

## Notes (non-blocking)
Note: ci-red: `tests / mutation` (job `161226851116`) failed at `d0eadbba678e` with `267` vs `254` unpinned sites (10 entries / 13 mutations); all 10 entries are listed under `## Unpinned sites`. `entry_config.py:453 BOOLOP` is collateral from `65915c84f67f` breaking pin `576e32d5`; the other 9 await CI mutation-autofix.
Note: root-cause-unanswered: `tests / nightly-status` (job `161226851164`) failed on scheduled run `52033890447` (`slow` failed on `aa618b5`, `2026-12-27T00:49:32+00:00`) and is omitted from `## Red checks`.
Note: tests-gap: `tests/entities.py` `_error_codes` omits `"night_below_limit"` (the code is tested in `_band_cases`, `tests/config_flow_steps.py`, `tests/features_model.py`, and `tests/features_plan.py`; all 6 translation files match `strings.json` with 0 missing / 0 extra keys).
Note: pending-ci: workflow run `52139482939` still had `governance / env-matrix`, `governance / instrument-self-tests`, `tests / arch-instrument`, `tests / browser`, `tests / closures`, `tests / coverage`, `tests / fast (3.14, 1-4/4)`, `tests / mutation-pins (1-3)`, and `tests / replay` in progress or queued; `tests / typing`, `tests / nightly-ha (floor)`, `tests / nightly-ha (stable)`, `governance / policy-docs`, `tests / closure-scope`, `arch-score / arch-score`, `budget-raise-gate`, `hassfest`, `validate-hacs`, and `CodeQL` passed. Both review-workflow `gate` jobs (`161231084560`, `161231285907`) failed only because run `52139482939` was still in progress.
Note: r12-move-m6-solve-frame: no blockers in `970d61592115` (`_framed`, `replace()` on `reference_end` and `OptimizationResult`, `n_objective_as_money.py` seams=0 and 5/5 perturbations seams=1, `arch-score` dS +3.7054 with `duplication_copies 3 -> 2`). Minor observation: `handed` in `tools/audit/classes/n_objective_as_money.py:scan_source` is file-scoped rather than `_framed`-scoped, so an unrelated `x.paid_cost_of` attribute read would trust `handed` when any call passes `paid_cost_of=`.
Note: r12-owner-night-minimum: no functional blockers in `618ba99df8` (`comfort_band.py` 10/10 in-memory mutations killed, `get_temp_bounds` / `solve_bands` / `holiday_setback` verified, `D6/claims.py` 0 false / 0 stale, translation parity 6/6, protected files untouched).
Note: forward-carry: both `Forward-carry` rows are dismissed (batch D unmerged on `origin/main`; part C pending confirmation).
Note: head-check: `refs/pull/4964/head` remained `d0eadbba678e4ec26eb88795badd408e18e085e0` throughout review; `d0eadbba678e` adds only `dev/programme/delivery/4964.md` on top of `62fecd61d359`.

Evidence: `ev/01_live_ci.txt`, `ev/02_metric_gamed_ast.txt`, `ev/03_checks.txt`, `ev/04_mutations_and_class.txt`.
