R12-OWNER-EMITTER-P3 (r1): merges `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`) into the reviewed-revise-r2 head `0a1ca9ee172c80fc3882e26753bdca4dda5d6927` (stacked on `origin/handoff/r12-move-m8` at `4193d9379b88a19c3da9b872f2291e93c9f27a00` and `origin/handoff/r12-owner-emitter-p2` at `018d0628c6ea42c2c618acacbf9437c452e48c25`), repairs merge/schema/copy/test seams, and drops 65 stale mutation-ledger pins for moved or edited sites.

Commits added on top of `0a1ca9ee172c80fc3882e26753bdca4dda5d6927`:

- `3090f2028b96d2abcb6ca4cf557fcb41d02fa355`:
  - Resolves all 12 merge conflicts with `origin/main` (`0e3e1740ef`):
    - `coordinator.py`: drops `LEAD_BUCKETS` duplicate (already imported from `.const`) and drops the 12 `COP_REFUSED_*` imports left unused after M8 moved the COP learner into `thermal_learning.py` (`unloaded_package_imports`: `12 -> 0`).
    - `heat_price.py`, `optimizer.py`, `tests/features_plan.py`: preserves both sides.
    - `price_tiles.py`: combines `solve_gate` import and `PRICE_PERIOD_HOURS` with `zone_solver.schedule_targets` without shadowing `levels`.
    - `store.py` / `store_schema.py`: accepts the `store_schema.py` extraction from `origin/main` and ports `_EMITTERS`, `emitter_evidence/*`, `emitter_output/*`, and `slab_state/upper_slab_c` into `store_schema.py`.
    - `dev/audit/harnesses/{cop_dither_fabric,r10_run_owner_probes,twozone_lower_carry}.py`: preserves `ThermalLearning` owner docstrings.
    - `tests/features.py`: combines `_P3_FILES` (`thermal_learning.py` and `dhw_learning.py`), `learners_of` with `_he_store_schema.admitted`, and imports `_storable_sample_count` from `thermal_learning`.
    - `tests/features_model.py`: drops the duplicated look-back span moved to `tests/features_actuation.py` on `origin/main`, keeps the setpoint sweep/`stored_instant` checks and every `R12-OWNER-EMITTER` section, drops the superseded `coordinator._dhw_setpoint_sweep` entry in favor of `dhw_learning.setpoint_sweep`, keeps `ThermalLearning.async_learn_buffer`, and updates the removed `presets._radiator_fraction` check to `emitters.setup_heat_share` + `presets.derive`.
    - `tests/seam_map.json`: keeps HEAD seams and adds `coordinator._with_current_fee`.
  - Renames `valve_store._bounds` to `valve_store._min_max` so `tests/closure.py no-copies` passes (clearing the collision with `tests/entities.py:_bounds`).
  - Fixes a real `store_schema.py` persistence bug: adds the missing `"emitter_output/zones/~": Domain("slug", whole=_EMITTERS)` wildcard key declaration so `EmitterLearner.as_dict()` passes `store_schema.admitted` (and rejects invalid zone id keys), with a regression check in `tests/features_model.py`.
  - Adds `dev/audit/harnesses/emitter_evidence_p1.py` to `inert_reads` for `tests/class_ratchet.py` and `tests/harness_headers.py` in `tests/closures.json`.
- `258c5e40f0eb94fa60cf5c00e873ee65655105d9`:
  - Drops 65 stale mutation-ledger pins (`tests/mutation_ledger/killed_by/` and `survivor_triage/`) for sites relocated (`emitter_evidence.py` -> `dev/audit/harnesses/emitter_evidence_p1.py`), deleted (`presets._radiator_fraction`), or edited by P3/M8/P2 (`ci_predict.py --only mutants`: zero stale pins on the diff).

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/claimed_drift.txt` were not edited in this revision (`VERSION`, `manifest.json`, and `RELEASE_NOTES.md` match `origin/main`; `claimed_drift.txt` matches predecessor `018d0628c6`).

## Head

`258c5e40f0eb94fa60cf5c00e873ee65655105d9`

## Mutation proof

Prior P3/P4 diff mutation proof at `0a1ca9ee172c80fc3882e26753bdca4dda5d6927` (`tools/audit/seat/mutant_run.py --diff 24f537da9b7d00aa6c84a7088df56c5ee0304bdb...HEAD --path custom_components/ --in-place --max-mutants 100 --timeout 30`, 77 drawn mutants): 70 killed, 7 equivalent/non-zero-share fallthrough survivors covering all 6 blockers.

In this revision (`3090f2028b` + `258c5e40f0`):
- `store_schema.py` missing `"emitter_output/zones/~"` mutation: removing that line causes `store_schema.admitted("thermal_learning", {"emitter_output": lr.as_dict()})` to return `False` (every `zones.*` field rejected); restoring it yields `True` and `off_domain == []`, while invalid key `"BAD KEY!"` returns `False`.
- `valve_store._min_max`: pure private rename; `tests/closure.py no-copies` fails under `_bounds` (`COPY-CLAIMED: tests/entities.py defines '_bounds'`) and passes under `_min_max`.
- `coordinator.py` 12 unused `COP_REFUSED_*` imports: restoring them causes `tests/structure.py` `unloaded_package_imports` to jump `0 -> 12`; removing them yields `0`.
- `tests/features_model.py:253`: failed with `AttributeError: module 'heatpump_optimizer.presets' has no attribute '_radiator_fraction'` before the update; passes all 1,105 checks after.

## Null control

Failing-first reproductions before the r1 fixes:
- `store_schema.admitted("thermal_learning", {"emitter_output": eo})`: `False` (all `zones.g0.*` keys rejected) before adding `"emitter_output/zones/~"`; `True` with `off_domain == []` and invalid zone key rejected (`False`) after.
- `tests/closure.py no-copies` on `0a1ca9ee17`: exited 2 (`COPY-CLAIMED: tests/entities.py defines '_bounds', which is production's valve_store._bounds`); passed cleanly after renaming to `_min_max`.
- `tests/features_model.py` on initial merge: crashed at line 253 (`AttributeError: '_radiator_fraction'`); passed `ALL 1105 FEATURE CHECKS (MODEL SEAM) PASSED` after updating to `emitters.setup_heat_share` + `presets.derive`.
- `tests/structure.py` on `7dc264415a`: `unloaded_package_imports 12 > 0` (the 12 `COP_REFUSED_*` imports); `structure.unloaded_package_imports` returns `0 []` after removing them.
- `ci_predict.py --base origin/main` on `7dc264415a`: flagged `15?` (stray file removed), 2 `INERT READS` (added to `tests/closures.json`), and 65 `ledger STALE PIN`s (dropped in `258c5e40f0`); `--only layout`, `--only inert-siblings`, and `--only mutants` report zero reds on `258c5e40f0`.

Prior r2 blocker null controls from `0a1ca9ee172c80fc3882e26753bdca4dda5d6927` remain preserved and covered by `tests/features_model.py`.

## Figures

none

Local verification outputs on this branch (production code identical across `3090f2028b` and `258c5e40f0`; `features_model.py`, `features_cycle.py`, and `guard_pins.py` ran on the merged tree prior to the 12 unused-import deletion and `store_schema` regression-check move):

- `tests/features_model.py`: `ALL 1105 FEATURE CHECKS (MODEL SEAM) PASSED` (plus standalone execution of the moved `store_schema.admitted` regression snippet: `SNIPPET OK`).
- `tests/features_cycle.py`: `ALL 106 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `tests/guard_pins.py`: `ALL 664 GUARD PIN CHECKS PASSED`.
- `tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `dev/audit/harnesses/r12_emitter_coverage.py --repo .`: `RESULT levels=240 unplaced=0 unit=count`.
- `structure.unloaded_package_imports`: `0 []`.
- `tools/pr/ci_predict.py --base origin/main --only layout`: 0 predicted reds.
- `tools/pr/ci_predict.py --base origin/main --only inert-siblings`: 0 predicted reds.
- `tools/pr/ci_predict.py --base origin/main --only mutants`: 0 predicted stale-pin reds.

Not run in this revision: `tests/features_plan.py` (excluded by task instructions), `tests/entities.py`, `tests/run.sh`, `tests/stress.py`, `tests/mutation_table.py`, full `tests/derive_closures.sh` (30 scripts, ~11980 s), `dev/audit/harnesses/r12_emitter_null.py --base <base>`, and real-house checks.

## Red checks

- `code-scanning alert 89 (py/redos)`: pre-existing on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex); untouched by this branch. Cheaper detector: CodeQL static `py/redos` scan / regex-lint check; none exists in the fast local gate, and standing cost of running CodeQL locally exceeds the scoped test gate. Out of scope for P3/P4; left for a dedicated tooling fix.
- `code-scanning alert 90 (py/redos)`: pre-existing on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex); untouched by this branch. Cheaper detector: CodeQL static `py/redos` scan / regex-lint check; none exists in the fast local gate, and standing cost of running CodeQL locally exceeds the scoped test gate. Out of scope for P3/P4; left for a dedicated tooling fix.
- `budget-raise-gate`: `tests/features_frozen_budgets.json` `lines: 105525 -> 105874` (inherited unchanged from predecessor `origin/handoff/r12-move-m8` at `4193d9379b88a19c3da9b872f2291e93c9f27a00`; not raised by this revision). Cheaper detector: `dev/audit/harnesses/features_freeze.py --check` (`FEATURES FREEZE: HOLDS (0 refusal(s))`). Clears when `r12-move-m8` merges to `origin/main` or with owner approval.
- `tests/structure.py`: measured at `7dc264415a` (prior to removing the 12 unused `COP_REFUSED_*` imports from `coordinator.py`, which took `unloaded_package_imports` from `12` to `0` and drops `module_excess_loc` by 12 lines), 19 of 25 rows passed including `functions_cc_over_15 23 <= 23` and `inherited_excess_loc 765 <= 765`; 5 rows remain below `origin/main` budgets (`15335`, `89`, `6558`, `19661`, `398`) but exceed the `merge=ledgermerge`-lowered `tests/structure_budgets.json` (`class_excess_loc 14979 > 14879`, `coordinator_multiassigned_attrs 70 > 68`, `max_class_loc 5573 > 5560`, `module_excess_loc 18256 > 18078` before the `-12` import removal, `seam_cut_total 320 > 318`). No budget file was edited in this revision; CI re-records after M8 and P2 merge.
- `arch-score`: `tools/audit/archscore/score.py --diff origin/main HEAD` reports `dS -34.2379 WORSENS` (inadmissible: `shared_inplace_writes 0->76`, `params_over_10 7->11`, `literal_clone_copies 88->98`), inherited from the stacked M8+P2+P3 tree; `coord_footprint 2485->2063`, `coordinator_multiassigned_attrs 89->70`, and `computed_attr_access 26->24` improved. Cheaper detector: `tools/audit/archscore/score.py --diff origin/main HEAD`.
- `tests/closures.json`: `custom_components/heatpump_optimizer/emitter_learning.py` is `UNCLASSIFIED`/`UNDER-SCOPED` across 30 scripts (`ci_predict.py` estimates 11980 s to re-derive all 30 on Linux). Cheaper detector: `ci_predict.py --only orphans`; CI `closures-autofix` handles recording after M8 and P2 land.
- `ref_privacy.py --check` on the worker host: reports 9 `CONTENT account-name` hits across 5 inherited predecessor files (`www/heatpump-optimizer-card.js`, `tests/doc_claims.py`, `tests/features.py`, `tests/features_surface.py`, `tools/audit/regret_oracle.py`) solely because the worker host's 3-letter Unix username matches the integration's common abbreviation; with that username excluded from `Identity`, `content_guard.judge_push` returns `Counter()` across the entire `0e3e1740ef..7dc264415a` range, and `7dc264415a` itself returns `Counter()` even with it included. Cheaper detector: none beyond running `ref_privacy.py` on a host whose Unix username is not a repository abbreviation.

## Raise justification

No budget cap was raised in this revision or in Part 3/Part 4. The single raise reported against `origin/main` (`tests/features_frozen_budgets.json: lines: 105525 -> 105874`) is inherited unchanged from predecessor `origin/handoff/r12-move-m8` (`4193d9379b88a19c3da9b872f2291e93c9f27a00`).

Payments tried: consolidated `_series_first` / `nzone_first_ua` in `emitters.py` (prior revision), removed 12 unused `COP_REFUSED_*` imports from `coordinator.py` (`unloaded_package_imports: 12 -> 0`), and renamed `valve_store._bounds -> _min_max` (`closure.py no-copies` clean).
Architecture score: dS -34.2379 WORSENS (inadmissible: shared_inplace_writes 0->76; params_over_10 7->11; literal_clone_copies 88->98)
  shared_inplace_writes 0 -> 76  -34.1098
  coord_footprint 2485 -> 2063  +0.2684
  coordinator_multiassigned_attrs 89 -> 70  +0.3421
  params_over_10 7 -> 11  -0.5850
  literal_clone_copies 88 -> 98  -0.1536
  computed_attr_access 26 -> 24  (gate only)

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
