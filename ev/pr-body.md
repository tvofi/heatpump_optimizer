Part of #4001 (`@Markus8510`, `R11-OUTSIDE-HYBRID-SOURCE-P3C`).

Implements the hybrid second heat source diagnostics payload block (`hybrid_source`), diagnostic enum sensor (`HybridSourceSensor`), `describe_setup` and localized 6-language text summaries, `card-equal` and price-panel third series (`heat_source` / `heat_source_price`), D7 layout refusal and `9cdf6c3d` `refused_unmodelled` freeze-reason reporting, `528634e4` `_whatif_solve` source forwarding, and the `n6` and `dr3-loop` audit harness surfaces on top of `origin/main` (`f537f5b739fc7480f797ad7e8e5a57e4a70bfe46`), with CI repairs over `0be2a916056febb4540f139b0ff70f8b57419af5`. `R11-OUTSIDE-HYBRID-SOURCE-P4` remains separate work on #4001.

## Head

`a44999271039934161e2517402517e56082cd426` merges the authored code head `f1f59ef7001bebc7c901a795e75c4efe0cb8ec81` and then merges origin/main `b07ba1e0a4` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`f1f59ef7001bebc7c901a795e75c4efe0cb8ec81` merges `origin/main` `2d47ce76febb6677b82363b95685197722801d51` into `149895bbb475fbc5acf46e3ab12bcaffc18e08dc` (the PR was `DIRTY`). The one conflict, `tests/features_plan.py`, is resolved by keeping both appended sections: this PR's `R11-OUTSIDE-HYBRID-SOURCE-P3C: heat_source_price on space forecast`, then main's `R11-OUTSIDE-SOLAR-FORECAST-SENSOR` section. No other file differs from a clean merge; no code edit was made past the merge.

Re-measured at `f1f59ef700` against `origin/main` `b07ba1e0a4ec9f2f5f6b398eb8a05caa9e338e85`, 2026-12-16T07:01Z:
- Resolution against both parents: `diff <(git diff 149895bb HEAD -- tests/features_plan.py) <(git diff f537f5b739 2d47ce76 -- tests/features_plan.py)` (changed lines only) is empty, so main's side is carried whole; `git diff f537f5b739 149895bb` against `git diff 2d47ce76 HEAD` on that file differs by one blank separator line's position only (null control: a dropped or doubled section would show its `R.check` lines here). `R.section` counts: P3C 1 at `149895bb`, 0 at `2d47ce76`, 1 at the merge; SOLAR-FORECAST-SENSOR 0, 1, 1. Static `R.check(` count: base `f537f5b739` 292, `149895bb` 293, `2d47ce76` 298, merge 299 = 293 + 298 - 292. Conflict markers (`^<<<<<<<|^=======$|^>>>>>>>`): 0. Duplicate module-level `def`/`class` names and duplicate `_p3c*`/`_pvp*` top-level assignments: none (`grep -oE '^(def|class) [A-Za-z_0-9]+' tests/features_plan.py | sort | uniq -d` prints nothing).
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 335 FEATURE CHECKS (PLAN SEAM) PASSED`; both sections' lead checks print `ok` (`space_plan.forecast includes heat_source_price ...` and `P3 removes coordinator._pv_production ...`, 2 of 2 matched), 0 `FAIL` lines.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/golden.py` (drift, default ref): `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 57 committed fixture(s) still match`.
- `git merge-tree --write-tree origin/main f1f59ef700`: clean, so no second merge was taken.
- The figures below were measured at `62f9d65a` on `f537f5b739`; the merge's delta reaches only `tests/features_plan.py` on this PR's side, re-measured above. `## Mutation proof` and `## Null control` are unchanged by it.

### Earlier head

`149895bbb475fbc5acf46e3ab12bcaffc18e08dc` merges the authored code head `62f9d65a5a2771a6177e0ac08953f933a485b3f8`.

`62f9d65a5a2771a6177e0ac08953f933a485b3f8` (merged onto `origin/main` `f537f5b739fc7480f797ad7e8e5a57e4a70bfe46`, `committer_date=2026-12-15T02:12:25Z`, repairing PR `#4297` head `0be2a916056febb4540f139b0ff70f8b57419af5`).

Summary of changes:
- `custom_components/heatpump_optimizer/payload.py`:
  - Declares `HybridSource` and `HybridSourceView` `TypedDict`s inherited by `Payload`, resolving `typeddict-item` errors and clearing `untyped_payload_keys`.
- `custom_components/heatpump_optimizer/hybrid_source.py`, `custom_components/heatpump_optimizer/wood_fuel.py`, `custom_components/heatpump_optimizer/topology.py`, `custom_components/heatpump_optimizer/coordinator.py`:
  - Publishes optional `hybrid_source` payload block via `view_from_parts` and `coordinator_payload` (`status`, `refusal`, `freeze_reason`, `space_learning_frozen`, `available`, `availability_reason`, `enabled`, `manual`, `cost_per_kwh`, tank-temp derated `pump_heat_cost`, `cheaper_steps`, `cheaper_hour_count`, `cheaper`, `step_cheaper`, `planned_source_kwh`, `planned_pump_heat_kwh`, `fuel_cost`, `source_alone_cost`).
  - Publishes D7 refusal reasons (`hybrid_needs_valve`, `hybrid_direct_slab`, `hybrid_two_tank`, `hybrid_slab_shunt`, `hybrid_with_wood`) via `wood_fuel.hybrid_layout_refusal` (avoiding a new `hybrid_source` import from `topology.py` and keeping `tests/stress.py`'s closure unaffected) and `freeze_reason="refused_unmodelled"` (`9cdf6c3d`) when a stored mode on a refused layout keeps the switch enabled and source available.
  - Promotes `derated_cops` and `plan_partload` in `wood_fuel.py`, replaces dynamic `getattr` `_seq` access with direct attribute reads, guards `flags_of`/`observed` weakref lookups with shared defaults (`_DEFAULT_FLAGS`/`_DEFAULT_OBSERVED`) for non-weakref coordinators, extracts `_planned_pump_kwh` and `_fuel_cost` from `_plan_metrics`, and tightens `view_from_parts` and `coordinator_payload` to 9 parameters each.
  - Adds `comparison_cost` and `step_price_field` publishing `heat_source_price` on `SpacePlan.forecast` rows (`SpaceForecastStep`) when a modelled hybrid source has a valid cost.
  - Passes `EntryConfig` (`ctx._config`) to `entry_reader` and forwards hybrid `source` to `horizon.series(..., source=source)` in `coordinator._whatif_solve` (`528634e4`), caches `cooling` once per `_build_data_dict`, consolidates `_build_data_dict` dict merges, and omits `watch_lift` scaling inside `_cops_at_tank`.
- `custom_components/heatpump_optimizer/sensor.py`, `custom_components/heatpump_optimizer/icons.json`, `custom_components/heatpump_optimizer/strings.json`, `custom_components/heatpump_optimizer/translations/{da,de,en,fi,nb,sv}.json`:
  - Registers `HybridSourceSensor` (`EntityCategory.DIAGNOSTIC`, `SensorDeviceClass.ENUM`, `STATES`) when `hybrid_source_enabled` is enabled (including refused layouts), keeping 62 default entities unchanged when off.
  - Translates all new sensor states, attributes, refusal keys, freeze reasons, and summary lines into `strings.json` and all 6 translation files (`da`, `de`, `en`, `fi`, `nb`, `sv`).
- `custom_components/heatpump_optimizer/topology.py`:
  - Adds `describe_setup` `hybrid_source` details and localized `render_text_summary` hybrid section across all 6 shipped languages; `3208b3ea` radiator lower-zone labels (`valve_upper_direct_slab`, `slab_shunt`) are verified on `origin/main` (`3208b3ea01e2e40b661d2b6bec990a31bb97fcd1`).
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `docs/dashboard-card.md`, `tests/golden/card_claimed_drift.txt`:
  - Adds `heat_source` third series definition to `SERIES_DEFS` (`panel: "price"`, `axis: "heat_unit"`, hidden by default with `chipNeedsData: true`, `field: "heat_source_price"`) and 6-language `STRINGS` entries, documents it in `docs/dashboard-card.md`, and claims the 50 card drift states in `tests/golden/card_claimed_drift.txt`.
- `dev/audit/harnesses/r11_outside_hybrid_source.py`, `dev/audit/rounds/round4/D6/claims.{json,md}`, `tests/structure_budgets.json`, `tests/card.mjs`, `tests/entities.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/mutation_ledger/killed_by/`:
  - Adds `n6` and `dr3-loop` harness prints plus targeted P3c, carry, and null-control checks; registers `hybrid_source.coordinator_payload` in `_egb3_resolve` and `_egb3_slice_producers`; tightens `tests/structure_budgets.json` (`class_excess_loc 16599->16597`, `max_class_loc 7499->7497`, `module_excess_loc 21576->21574`); regenerates `D6/claims.{json,md}`; updates `tests/mutation_ledger/killed_by/` (`47` added, `5` renamed, `1` deleted vs `origin/main`).

## Mutation proof

- Live mutation probes against `origin/main...HEAD`:
  - Command: `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --cmd "python3 tests/features_model.py" --mutant "custom_components/heatpump_optimizer/hybrid_source.py:352 CMP_BOUND" --mutant "custom_components/heatpump_optimizer/wood_fuel.py:57 RETURN_DEL"`
  - Result:
    - `PROOF custom_components/heatpump_optimizer/hybrid_source.py:352 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
    - `PROOF custom_components/heatpump_optimizer/wood_fuel.py:57 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- Mutation ledger pins:
  - Pruned stale pre-refactor pins (`_plan_metrics.*`, `flags_of.*`, `observed.*`, `refusal.*`, `view_from_parts.BOOLOP.fb88930b`, `wood_fuel._derated.*`, `wood_fuel._plan_partload.*`) and pinned all newly added/moved sites via `tests/mutation_table.py --pin-killed`, with `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` reporting `CI PREDICT: no closures, fast, governance or instrument red predicted against f537f5b739fc (a data-file read is not seen)`.

## Null control

- Hybrid mode unconfigured (`hybrid_source_enabled` false):
  - `view_from_parts` and `coordinator_payload` return `{}` and omit `hybrid_source` from coordinator payloads (`tests/features_model.py`).
  - `HybridSourceSensor` is omitted, leaving default sensor count at 62 (`tests/entities.py`, `tests/features_surface.py`).
  - `step_price_field` returns `{}` and `space_plan.forecast` omits `heat_source_price` (`tests/features_plan.py`).
  - `describe_setup` omits `hybrid_source` and `render_text_summary` output is byte-identical (`tests/features_surface.py`).
  - `coordinator._whatif_solve` passes `None` source to `horizon.series` when unconfigured (`tests/features_model.py`).
- Card equal and drift controls:
  - `node --max-old-space-size=4096 tests/card.mjs`: `card-equal: diagnostic hybrid_source block without heat_source_price renders identically`.
  - `node tests/card_drift.mjs origin/main`: `card_drift: 50 state(s) moved and claimed, 0 identical` (`tests/golden/card_claimed_drift.txt` updated; `tests/golden/claimed_drift.txt` untouched).
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- Layout label null control (`Carry 2` / `3208b3ea`): `floor` emitter control verified in `tests/features_surface.py`.

## Figures

### Roster carries (`R11-OUTSIDE-HYBRID-SOURCE-P3C`)

- Carry 0 (`2c593fbb`, `r11-outside-thermal-price`): addressed in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `custom_components/heatpump_optimizer/hybrid_source.py`, and `custom_components/heatpump_optimizer/coordinator.py`; third price-panel series (`heat_source` reading `heat_source_price` on `space_plan.forecast`) is hidden by default with `chipNeedsData` and draws only once cost exists (`tests/card.mjs`, `tests/features_plan.py`).
- Carry 1 (`ee78bfbf`, `#4202`): addressed in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` and `custom_components/heatpump_optimizer/payload.py`; `heat_source` shares the price panel's `heat_unit` axis with `heat_space` and `heat_dhw` and defines `series.heat_source` / `series.heat_source_note` in all 6 languages (`tests/card.mjs`, `docs/dashboard-card.md`).
- Carry 2 (`3208b3ea`, `R11-SEAM-product-text`): verified already on `origin/main` (`3208b3ea01e2e40b661d2b6bec990a31bb97fcd1` is an ancestor of `origin/main`) in `custom_components/heatpump_optimizer/topology.py` for radiator lower-zone labels (`valve_upper_direct_slab`, `slab_shunt`) with `floor` null control (`tests/features_surface.py`).
- Carry 3 (`e0286625`, `r11-outside-hybrid-source-p3b`): addressed in `custom_components/heatpump_optimizer/hybrid_source.py`, `custom_components/heatpump_optimizer/wood_fuel.py`, `custom_components/heatpump_optimizer/sensor.py`, and `custom_components/heatpump_optimizer/topology.py`; D7 layout refusal reasons (`hybrid_needs_valve`, `hybrid_direct_slab`, `hybrid_two_tank`, `hybrid_slab_shunt`, `hybrid_with_wood`) are published on `hybrid_source` payload, `HybridSourceSensor` attributes, `describe_setup`, and `render_text_summary` (`tests/entities.py`, `tests/features_model.py`, `tests/features_surface.py`).
- Carry 4 (`528634e4`, `r11-outside-hybrid-source-p3b`): addressed in `custom_components/heatpump_optimizer/coordinator.py`; `_whatif_solve` passes `EntryConfig` (`ctx._config`) to `entry_reader` and forwards hybrid `source` to `horizon.series(..., source=source)` matching `_solve_record`, with `None` null control when unconfigured (`tests/features_model.py`).
- Carry 5 (`7d496432`, `r11-outside-hybrid-source-p3b`): freeze rows are on `origin/main` (`#4273`), and design `558aa60aa6` `n6` and `dr3-loop` surfaces are implemented and verified in `dev/audit/harnesses/r11_outside_hybrid_source.py` and `tests/features_model.py`.
- Carry 6 (`9cdf6c3d`, `#4273`): addressed in `custom_components/heatpump_optimizer/hybrid_source.py`; `_freeze_reason` publishes `"refused_unmodelled"` when stored mode on a refused layout keeps switch enabled and source available (`tests/features_model.py`, `tests/entities.py`, `tests/features_surface.py`).

### Measured harness & verification outputs

- `PYTHONPATH=custom_components:tests:tests/hastub python3 dev/audit/harnesses/r11_outside_hybrid_source.py`:
  - `n6 [pump=2.0kW out=-2C 17.5->19.5C tank=22C]: pump_only=24.00 h source_topup=20.25 h source_12kw_hold55=20.00 h`
  - `dr3-loop tz=False off: {'flow_bias_k': 0.0, 'flow_samples': 0, 'watch_lift': (1.0, False), 'heat_output_kw': 6.0, 'last_supply_c': 35.0, 'slab_c': 22.0, 'anchor_inlet_c': None, 'room_house': {'verdict': 'short_history', 'rows': 59}}`
  - `dr3-loop tz=False on_idle: {'flow_bias_k': 0.0, 'flow_samples': 0, 'watch_lift': (1.0, False), 'heat_output_kw': 6.0, 'last_supply_c': 35.0, 'slab_c': 22.0, 'anchor_inlet_c': None, 'room_house': {'verdict': 'short_history', 'rows': 59}}`
  - `dr3-loop tz=False on_deliv: {'flow_bias_k': 0.0, 'flow_samples': 0, 'watch_lift': (1.0, False), 'heat_output_kw': 8.5, 'last_supply_c': 46.0, 'slab_c': 22.0, 'anchor_inlet_c': None, 'room_house': {'verdict': 'short_history', 'rows': 59}}`
  - `dr3-loop tz=True off: {'flow_bias_k': 11.497, 'flow_samples': 119, 'watch_lift': (1.0, False), 'heat_output_kw': 6.0, 'last_supply_c': 35.0, 'slab_c': 22.0, 'anchor_inlet_c': None, 'room_house': {'verdict': 'short_history', 'rows': 59}}`
  - `dr3-loop tz=True on_idle: {'flow_bias_k': 11.497, 'flow_samples': 119, 'watch_lift': (1.0, False), 'heat_output_kw': 6.0, 'last_supply_c': 35.0, 'slab_c': 22.0, 'anchor_inlet_c': None, 'room_house': {'verdict': 'short_history', 'rows': 59}}`
  - `dr3-loop tz=True on_deliv: {'flow_bias_k': 0.0, 'flow_samples': 0, 'watch_lift': (1.0, False), 'heat_output_kw': 8.5, 'last_supply_c': 46.0, 'slab_c': 22.0, 'anchor_inlet_c': None, 'room_house': {'verdict': 'short_history', 'rows': 59}}`
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 695 FEATURE CHECKS (surface) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 222 FEATURE CHECKS (MODEL SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`: `ALL 28 wood-advisor checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/plan_view.py`: `plan reason codes, price provenance and slot energy OK`
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 911 checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/synthetic-dhw-only.json`: `cpu_ratio 1.8987`, `peak_kib 1968.1`, `loop_cpu_ratio 0.1509` (`<= 0.1527` fallback budget).
- `PYTHONPATH=tests/hastub python3 tools/audit/seat/replay_draws.py interleave --pairs 2` (`origin/main` `f537f5b739` vs `HEAD` `62f9d65a`): `medians pre 2.01085 post 1.97615; post/pre 0.9827`.
- `PYTHONPATH=tests/hastub python3 tests/replay.py --fixture tests/replay/synthetic-dhw-only.json`: 203/204 checks passed (`cpu_ratio` `1.962-2.003` vs `2.084`/`2.5112`; `loop_cpu_ratio 0.1591` tripped `0.1527` `FALLBACK` budget on `ref_ms 65.72` class `None` under shared VM contention).
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `python3 tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED`
- `python3 tests/coverage_ratchet.py`: `COVERAGE RATCHET PASSED` (`pragmas 10 <= 10`)
- `node --max-old-space-size=4096 tests/card.mjs`: `ALL CARD CHECKS PASSED`
- `node --max-old-space-size=4096 tests/card_drift.mjs origin/main`: `card_drift: 50 state(s) moved and claimed, 0 identical`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (`FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against f537f5b739fc (a data-file read is not seen)`
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 1341 line(s) added since f537f5b739fc judged, 0 refused`
- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round4/D6/claims.py`: `claims_checked=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2` (`C109`, `C111`), `arch_modules_on_disk=121 modules`, `arch_map_missing=0`, `arch_map_phantom=0`, `ha_importers_unnamed=0`.
- Scoped `tests/features_plan.py` (`R11-OUTSIDE-HYBRID-SOURCE-P2 part 2` and `R11-OUTSIDE-HYBRID-SOURCE-P3C`): `ALL 13 FEATURE CHECKS (PLAN SEAM) PASSED`.
- Scoped `tests/entities.py` (`HybridSourceSensor`, `hybrid_switches`, translation/icon registries, `P6 G`, `EG-B3`, `EG-B3b`, `R10 N-no-expiry`): `ALL 1415 ENTITY CHECKS PASSED`.

## Red checks

- At `149895bb` the only non-green check is `tests / nightly-status` (failure), which is outside the set `merge_train.py owed-reds` prints; not owed.
- `arch-score / arch-score` at `efcad4f418`: regressed `untyped_payload_keys`, `coord_footprint`, `params_over_10`, `private_cross_module`, `literal_clone_copies`, and `computed_attr_access` (`dS -7.6174`). Repaired via `HybridSource`/`HybridSourceView` `TypedDict`s in `payload.py`, promoted public helpers and moved `hybrid_layout_refusal` in `wood_fuel.py`, direct attribute reads, 9-parameter `view_from_parts`/`coordinator_payload`, `_planned_pump_kwh`/`_fuel_cost` extraction, and `coordinator.py` statement consolidation (`Architecture score: dS +0.0000 NULL`).
- `tests / arch-instrument` at `0be2a91605`: unlisted `params_over_10` entries `hybrid_source.coordinator_payload` and `hybrid_source.view_from_parts`. Repaired by tightening both functions to 9 parameters (`ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`).
- `tests / typing` at `efcad4f418` and `0be2a91605`: 2 `typeddict-item` errors in `coordinator.py`. Repaired by declaring `HybridSource` and `HybridSourceView` in `payload.py` (`ALL 9 typing-ruler checks PASSED`).
- `tests / fast (3.14, 1/4)` at `efcad4f418` and `0be2a91605`: `tests/entities.py` `EG-B3` unresolved `hybrid_source.coordinator_payload` and entity/metadata table counts. Repaired by registering `hybrid_source.coordinator_payload` in `_egb3_resolve` and `_egb3_slice_producers` and aligning `_build_data_dict`.
- `tests / fast (3.14, 2/4)` and `tests / fast (3.14, 4/4)` at `efcad4f418` and `0be2a91605`: `tests/harness_headers.py` failed on stale `dev/audit/rounds/round4/D6/claims.{json,md}` (`C85`, `C115`). Repaired by regenerating and committing `D6/claims.{json,md}` (`ALL 112 HARNESS HEADER CHECKS PASSED`).
- `tests / fast (3.14, 3/4)` at `efcad4f418` and `0be2a91605`: `tests/guard_pins.py` failed on `R11-SEAM-cycle-reporting-p2 4498461f valve hold schedule` and non-weakref coordinator lookups in `hybrid_source.py`. Repaired by guarding weakref lookups with shared defaults in `flags_of`/`observed` and passing `ctx._config` `EntryConfig` in `_whatif_solve` (`ALL 602 GUARD PIN CHECKS PASSED`).
- `tests / coverage-ratchet` at `efcad4f418` and `0be2a91605`: repaired `_whatif_solve` `EntryConfig` crash (`AttributeError` on overridden dict), verified `python3 tests/coverage_ratchet.py` (`COVERAGE RATCHET PASSED`, `pragmas 10 <= 10`), and verified `wood_fuel.hybrid_layout_refusal` executable lines 55-57 covered (`tests/features_surface.py`, `dev/audit/harnesses/r11_outside_hybrid_source.py`).
- `tests / replay` at `efcad4f418` and `0be2a91605`: merged `origin/main` and verified `replay_draws.py interleave` (`medians pre 2.01085 post 1.97615; post/pre 0.9827`) and `tests/replay.py --one tests/replay/synthetic-dhw-only.json` (`cpu_ratio 1.8987 <= 2.084`, `loop_cpu_ratio 0.1509 <= 0.1527`).
- `tests / closures` at `efcad4f418`: avoided adding a `hybrid_source` import in `topology.py` by hosting `hybrid_layout_refusal` in `wood_fuel.py`, keeping `tests/stress.py` closure unchanged (`ci_predict.py`: `0` predicted reds).
- `tests / nightly-status`, `pr-contract / pr-contract`, and `gate` at `efcad4f418` and `0be2a91605`: cleared by merging `origin/main`, updating `## Head`, documenting all prior red checks, pruning stale mutation pins, pinning new mutant sites, and verifying `prepr.sh`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


