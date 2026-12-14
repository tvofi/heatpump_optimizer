Part of #4001 (`@Markus8510`, `R11-OUTSIDE-HYBRID-SOURCE-P3C`).

Implements the hybrid second heat source diagnostics payload block (`hybrid_source`), diagnostic enum sensor (`HybridSourceSensor`), `describe_setup` and localized 6-language text summaries, `card-equal` and price-panel third series (`heat_source` / `heat_source_price`), D7 layout refusal and `9cdf6c3d` `refused_unmodelled` freeze-reason reporting, `528634e4` `_whatif_solve` source forwarding, and the `n6` and `dr3-loop` audit harness surfaces on top of `origin/main` (`41015b806c54db1669df30722ff1dbfefd7dd947`). `R11-OUTSIDE-HYBRID-SOURCE-P4` remains separate work on #4001.

## Head

`4062882e28252bbe6895524e97702ae98b2339c1` (based on `origin/main` `41015b806c54db1669df30722ff1dbfefd7dd947`, `committer_date=2026-12-14T15:05:07Z`).

Summary of changes:
- `custom_components/heatpump_optimizer/hybrid_source.py`, `custom_components/heatpump_optimizer/payload.py`, `custom_components/heatpump_optimizer/coordinator.py`:
  - Publishes optional `hybrid_source` payload block via `view_from_parts` and `coordinator_payload` (`status`, `refusal`, `freeze_reason`, `space_learning_frozen`, `available`, `availability_reason`, `enabled`, `manual`, `cost_per_kwh`, tank-temp derated `pump_heat_cost`, `cheaper_steps`, `cheaper_hour_count`, `cheaper`, `step_cheaper`, `planned_source_kwh`, `planned_pump_heat_kwh`, `fuel_cost`, `source_alone_cost`).
  - Publishes D7 refusal reasons (`hybrid_needs_valve`, `hybrid_direct_slab`, `hybrid_two_tank`, `hybrid_slab_shunt`, `hybrid_with_wood`) and `freeze_reason="refused_unmodelled"` (`9cdf6c3d`) when a stored mode on a refused layout keeps the switch enabled and source available.
  - Adds `comparison_cost` and `step_price_field` publishing `heat_source_price` on `SpacePlan.forecast` rows (`SpaceForecastStep`) when a modelled hybrid source has a valid cost.
  - Passes hybrid `source` to `horizon.series(..., source=source)` in `coordinator._whatif_solve` (`528634e4`) and omits `watch_lift` scaling inside `_cops_at_tank`.
- `custom_components/heatpump_optimizer/sensor.py`, `custom_components/heatpump_optimizer/icons.json`, `custom_components/heatpump_optimizer/strings.json`, `custom_components/heatpump_optimizer/translations/{da,de,en,fi,nb,sv}.json`:
  - Registers `HybridSourceSensor` (`EntityCategory.DIAGNOSTIC`, `SensorDeviceClass.ENUM`, `STATES`) when `hybrid_source_enabled` is enabled (including refused layouts), keeping 62 default entities unchanged when off.
  - Translates all new sensor states, attributes, refusal keys, freeze reasons, and summary lines into `strings.json` and all 6 translation files (`da`, `de`, `en`, `fi`, `nb`, `sv`).
- `custom_components/heatpump_optimizer/topology.py`:
  - Adds `describe_setup` `hybrid_source` details and localized `render_text_summary` hybrid section across all 6 shipped languages; `3208b3ea` radiator lower-zone labels (`valve_upper_direct_slab`, `slab_shunt`) are verified on `origin/main` (`3208b3ea01e2e40b661d2b6bec990a31bb97fcd1`).
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `docs/dashboard-card.md`, `tests/golden/card_claimed_drift.txt`:
  - Adds `heat_source` third series definition to `SERIES_DEFS` (`panel: "price"`, `axis: "heat_unit"`, hidden by default with `chipNeedsData: true`, `field: "heat_source_price"`) and 6-language `STRINGS` entries, documents it in `docs/dashboard-card.md`, and claims the 50 card drift states in `tests/golden/card_claimed_drift.txt`.
- `dev/audit/harnesses/r11_outside_hybrid_source.py`, `tests/card.mjs`, `tests/entities.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/mutation_ledger/killed_by/`:
  - Adds `n6` and `dr3-loop` harness prints plus targeted P3c, carry, and null-control checks, and updates 45 killed-by mutation ledger files (`44` added, `1` replaced).

## Mutation proof

- Live mutation probe against `origin/main...HEAD`:
  - Command: `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:11050 LINE_REVERT' --cmd 'python3 tests/features_model.py'`
  - Result: `PROOF custom_components/heatpump_optimizer/coordinator.py:11050 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- Mutation ledger pins:
  - 44 `tests/mutation_ledger/killed_by/` files added and 1 replaced (`SpaceHeatingPlanSensor.extra_state_attributes.RETURN_DEL`), with `python3 tools/pr/ci_predict.py --base origin/main` reporting `CI PREDICT: no closures, fast, governance or instrument red predicted against 41015b806c54 (a data-file read is not seen)`.

## Null control

- Hybrid mode unconfigured (`hybrid_source_enabled` false):
  - `view_from_parts` and `coordinator_payload` return `{}` and omit `hybrid_source` from coordinator payloads (`tests/features_model.py`).
  - `HybridSourceSensor` is omitted, leaving default sensor count at 62 (`tests/entities.py`, `tests/features_surface.py`).
  - `step_price_field` returns `{}` and `space_plan.forecast` omits `heat_source_price` (`tests/features_plan.py`).
  - `describe_setup` omits `hybrid_source` and `render_text_summary` output is byte-identical (`tests/features_surface.py`).
  - `coordinator._whatif_solve` passes `None` source to `horizon.series` when unconfigured (`tests/features_model.py`).
- Card equal and drift controls:
  - `node tests/card.mjs`: `card-equal: diagnostic hybrid_source block without heat_source_price renders identically`.
  - `node tests/card_drift.mjs`: `card_drift: 50 state(s) moved and claimed, 0 identical` (`tests/golden/card_claimed_drift.txt` updated; `tests/golden/claimed_drift.txt` untouched).
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- Layout label null control (`Carry 2` / `3208b3ea`): `floor` emitter control verified in `tests/features_surface.py`.

## Figures

### Roster carries (`R11-OUTSIDE-HYBRID-SOURCE-P3C`)

- Carry 0 (`2c593fbb`, `r11-outside-thermal-price`): addressed in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `custom_components/heatpump_optimizer/hybrid_source.py`, and `custom_components/heatpump_optimizer/coordinator.py`; third price-panel series (`heat_source` reading `heat_source_price` on `space_plan.forecast`) is hidden by default with `chipNeedsData` and draws only once cost exists (`tests/card.mjs`, `tests/features_plan.py`).
- Carry 1 (`ee78bfbf`, `#4202`): addressed in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` and `custom_components/heatpump_optimizer/payload.py`; `heat_source` shares the price panel's `heat_unit` axis with `heat_space` and `heat_dhw` and defines `series.heat_source` / `series.heat_source_note` in all 6 languages (`tests/card.mjs`, `docs/dashboard-card.md`).
- Carry 2 (`3208b3ea`, `R11-SEAM-product-text`): verified already on `origin/main` (`3208b3ea01e2e40b661d2b6bec990a31bb97fcd1` is an ancestor of `origin/main`) in `custom_components/heatpump_optimizer/topology.py` for radiator lower-zone labels (`valve_upper_direct_slab`, `slab_shunt`) with `floor` null control (`tests/features_surface.py`).
- Carry 3 (`e0286625`, `r11-outside-hybrid-source-p3b`): addressed in `custom_components/heatpump_optimizer/hybrid_source.py`, `custom_components/heatpump_optimizer/sensor.py`, and `custom_components/heatpump_optimizer/topology.py`; D7 layout refusal reasons (`hybrid_needs_valve`, `hybrid_direct_slab`, `hybrid_two_tank`, `hybrid_slab_shunt`, `hybrid_with_wood`) are published on `hybrid_source` payload, `HybridSourceSensor` attributes, `describe_setup`, and `render_text_summary` (`tests/entities.py`, `tests/features_model.py`, `tests/features_surface.py`).
- Carry 4 (`528634e4`, `r11-outside-hybrid-source-p3b`): addressed in `custom_components/heatpump_optimizer/coordinator.py`; `_whatif_solve` passes the hybrid `source` to `horizon.series(..., source=source)` matching `_solve_record`, with `None` null control when unconfigured (`tests/features_model.py`).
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
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 200 FEATURE CHECKS (MODEL SEAM) PASSED`
- `PYTHONPATH=tests:tests/hastub python3 tests/case_select.py run tests/features_plan.py` (5-span P3C closure): `CASES: SCOPED tests/features_plan.py -- 5 of 22 spans`, `ALL 128 FEATURE CHECKS (PLAN SEAM) PASSED`
- `env -u BASH_ENV PYTHONPATH=tests:tests/hastub python3 tests/case_select.py run tests/entities.py` (40-span P3C + sensor/translation/metadata + `Nightly leftover A6/A11/A12/A13` closure; run with `BASH_ENV` unset so `#2835` stand-in PATH isolation check holds): `CASES: SCOPED tests/entities.py -- 40 of 67 spans`, `ALL 1987 ENTITY CHECKS PASSED` (31-span P3C closure without `#2835`: `ALL 1289 ENTITY CHECKS PASSED`)
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED`
- `node tests/card_drift.mjs`: `card_drift: 50 state(s) moved and claimed, 0 identical`
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 908 checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (`FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`)
- `python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 41015b806c54 (a data-file read is not seen)`
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 1304 line(s) added since 41015b806c54 judged, 0 refused`
- `dev/audit/rounds/round4/D6/claims.py` (checked on temp checkout of `HEAD`, working tree restored clean): `claims_stale=0`, `claims_unverifiable=2` (`C109`, `C111`), `arch_modules_on_disk=121 modules`, `arch_map_missing=0`, `arch_map_phantom=0`, `ha_importers_unnamed=0`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
