Part of #4001 (`@Markus8510`, `R11-OUTSIDE-HYBRID-SOURCE-P3C`).

Implements the hybrid second heat source diagnostics payload block (`hybrid_source`), diagnostic enum sensor (`HybridSourceSensor`), `describe_setup` and localized 6-language text summaries, `card-equal` and price-panel third series (`heat_source` / `heat_source_price`), D7 layout refusal and `9cdf6c3d` `refused_unmodelled` freeze-reason reporting, `528634e4` `_whatif_solve` source forwarding, and the `n6` and `dr3-loop` audit harness surfaces on top of `origin/main` (`f537f5b739fc7480f797ad7e8e5a57e4a70bfe46`), with CI repairs over `0be2a916056febb4540f139b0ff70f8b57419af5`. `R11-OUTSIDE-HYBRID-SOURCE-P4` remains separate work on #4001.

## Head

`b1e5fbbae97f5f50a3da9ac8e53f5f4bdf6d1de3` merges `origin/main` `3efca419f5cf325ea99f6190ce0aa23aa48b92f3` (2026-12-16T22:53Z) into PR head `7679b3c3d310d248ed1acb820c39ed9490f94d08`, which read `DIRTY` (`git merge-tree --write-tree origin/main 7679b3c3d3` reported a content conflict in `tests/card.mjs`). No production line is changed by the resolution: the `+`/`-` lines of `git diff $(git merge-base HEAD^1 HEAD^2) HEAD^1 -- custom_components` (the PR's own production delta) and of `git diff HEAD^2 HEAD -- custom_components` (this head against main) are identical (`diff` of the two, exit 0); a resolution that changed production would make them differ.

Resolution (union, no side taken): `tests/card.mjs`'s one conflict was two independent `{ ... }` blocks appended at the same place, this PR's `R11-OUTSIDE-HYBRID-SOURCE-P3C` card-equal/third-series block and main's `R11-AI-SETUP-ASSISTANT-P2` setup-assistant block, sharing the closing brace. The resolution keeps this PR's block, closes it, then keeps main's block byte for byte. Every other file merged cleanly or by the repository's drivers (`tests/structure_budgets.json`, `tests/closures.json`, `tests/golden/card_claimed_drift.txt`, `dev/audit/rounds/round4/D6/claims.{json,md}`).
- `PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card.mjs` at this head: `ALL CARD CHECKS PASSED`, exit 0, with this PR's four checks (`SERIES_DEFS defines heat_source ...`, `card STRINGS include series.heat_source ...`, `card-equal: diagnostic hybrid_source block ...`, `price panel third series appears ...`) and main's five (`setup assistant section is hidden from non-admin users`, `... renders for admins ...`, `Show what is sent ...`, `validate renders table ...`, `apply calls suggest_settings with stage true`) each printed `ok`. Null control: a resolution taking either side alone would print only four or only five of those nine names (`grep -c` of them in the log reads 9).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The driver-merged budgets keep this PR's recorded raise at the same deltas over main: `git diff origin/main b1e5fbbae9 -- tests/structure_budgets.json` reads `class_excess_loc` 16580 -> 16583, `max_class_loc` 7487 -> 7490, `module_excess_loc` 21599 -> 21626 (+3, +3, +27, as `## Raise justification` records against the earlier base).
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.
- `python3 tests/doc_claims.py`: exit 0. Round-note `vacuous_probe.py` on this body: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0`. Scoped `tools/pr/prepr.sh` (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) on this body at this head: rc=0.

### Head before the merge

`7679b3c3d310d248ed1acb820c39ed9490f94d08` merges the authored code head `635dd7a41bf062f3cbaf814edcd3845fc81aa41b`.

Code head `635dd7a41bf062f3cbaf814edcd3845fc81aa41b`, one commit over PR head `0ceb468b4b1830eb10719a51850095d9a7ec1418` (the `ci: merge main` bot commit, merge base `8753aa6d14b1f5391f30697363f9cd96a4e132d9`); `origin/main` `7c4763c024278bf0069601d5aa0c47791942471e` at 2026-12-16T18:30Z, `git merge-tree --write-tree origin/main HEAD` clean (exit 0), so no merge taken.

Repair: `tests / fast (3.14, 3/4)` at `0ceb468b4b` failed in `tests/features_model.py`'s `dr3-loop` block with `TypeError: _fold_flow_lift() missing 1 required positional argument: 'split'`, because main's #4308 (`c6628769c2`) gave `coordinator._fold_flow_lift(coord, now, split)` the closed interval's split. The block now passes `_cc._commanded_split()`, as every other caller in `tests/features.py` does (`grep -n "_fold_flow_lift(" tests/features.py`: 10 calls, each passing `._commanded_split()`). The assertion is unchanged.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py` at the head: `ALL 230 FEATURE CHECKS (MODEL SEAM) PASSED`, `ok dr3-loop`.
- Null control (the guard broken): `hybrid_source.freeze_fields`'s `(reason is None and delivered > 0.0)` edited to `(reason is None and False)` by hand, the same run reads `FAIL dr3-loop ... [wl=((1.0, False), (1.0, False)) samples=(1, 1)]` and `5 of 230 FEATURE CHECKS (MODEL SEAM) FAILED`; the unbroken arm's `samples == 1` shows the fold does run under the passed split.
- `FAIL a16:debug_inline [the download 1294B against the 40000B cap; 0 row(s) inline]` in that job log is a negative case of `tests/debug_collect.py`'s self-test of `nightly_ha.check_a16`, not a failure: `PYTHONPATH=tests/hastub python3 tests/debug_collect.py` prints that line at line 136 and ends `ALL 200 DEBUG COLLECT CHECKS PASSED` at this head and at `origin/main` `7c4763c024278bf0069601d5aa0c47791942471e` alike (exit 0 both).
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge base> ./tests/run.sh` at this head: `MODE: SCOPED -- 36 script(s) run, 5 scoped out`, ending `38 TEST SCRIPT(S) PASSED; 4 SCOPED OUT AND NOT RUN`, `EXIT 0` (its `FAIL` lines are self-tests' negative cases, e.g. the a16 line above; a real failure ends the run non-zero). `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`. `python3 tests/doc_claims.py`: exit 0. Round-note `vacuous_probe.py` on this body: `VACUOUS-PROBE: PASS ... rule A 0, B 0, C 0`. Scoped `tools/pr/prepr.sh` (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`): rc=0.

### Previous head

`412c2ba2264b692c61fa55667b397694a59f4f5e` merges the authored code head `58fbdc248ca9851a46db6068aac163bceb04a45b`.

Code head `58fbdc248ca9851a46db6068aac163bceb04a45b`. Re-cut (round 2) of block `Fix review: blocked a44999271039934161e2517402517e56082cd426` (verdict/4297 `e6ec7cbf94`), on top of `a44999271039934161e2517402517e56082cd426`, origin/main `b07ba1e0a4ec9f2f5f6b398eb8a05caa9e338e85` (the merge base; `git merge-tree --write-tree origin/main HEAD` clean, so no merge taken), 2026-12-16.

Repairs:
- **architecture-unsound (refusal table).** The D7 layout-refusal table stays in `hybrid_source.py` as main holds it (`_LAYOUT_REFUSALS`, `REFUSED_WITH_WOOD`, `refusal()` byte-identical to main's body); `topology._hybrid_setup_summary` calls `hybrid_source.refusal(config)`. The move into `wood_fuel.py` (`_HYBRID_LAYOUT_REFUSALS`, `hybrid_layout_refusal()`, the `"hybrid_with_wood"` literal) is undone, with its ledger pin; main's `refusal.RETURN_DEL.6837d99b` pin returns. No import cycle: each of `topology`, `hybrid_source`, `wood_fuel` imports first in a fresh interpreter (`python3 -c "import heatpump_optimizer.<m>"`, 3 of 3 ok), and `tests/structure.py` reads `import_cycle_modules 0 <= 0`. `tests/stress.py`'s closure gains `hybrid_source.py` (`./tests/derive_closures.sh --single tests/stress.py`, exit 0, 58 files; the only `tests/closures.json` line moved).
- **mutation-vacuous.** `observed()`'s non-weakref guard: `tests/features_model.py` checks `observed(object())` and `flags_of(object())` return the defaults. The space plan's `hybrid_source` attribute and its `_unrecorded_attributes` entry: a check in `tests/features_surface.py`'s hybrid section (space plan publishes it, DHW plan does not, absent without one, recorder-excluded). It lives there, not in `tests/entities.py`, because `mutant_run.py` reads `tests/entities.py` UNMEASURED on this host (exit 1 on the unedited tree, both `--copy-tree` and `--in-place`), while a direct run passes (`ALL 3107 ENTITY CHECKS PASSED`). Kills under Mutation proof below.
- **Settled (a): `_p3c_want_costs`.** `pump_heat_cost` and `cheaper_steps` are pinned by value (`[0.147, 0.468, 0.118, 0.653]`, `[False, True, False, False]`), no longer recomputed with `compute_cop`/`derated_cops`/`plan_partload`/`cheaper_steps`.
- **Settled (b): line joins.** The joins of untouched code in `coordinator._whatif_solve` (`cap_extra`, `simulate_wood_slots`, `SolveInputs(`) and in `sensor.py`'s `_PlanSensorBase` literals (the six-key set, `dhw_windows_spec`, `projection`, `horizon_hours`, `resolved_spec`, `dhw_min_temperature_max`) are undone. The budgets then move up, recorded under Raise justification below.

### Earlier head (figures below are of that head unless this re-cut re-took them)

`149895bbb475fbc5acf46e3ab12bcaffc18e08dc` merges the authored code head `62f9d65a5a2771a6177e0ac08953f933a485b3f8`.

`62f9d65a5a2771a6177e0ac08953f933a485b3f8` (merged onto `origin/main` `f537f5b739fc7480f797ad7e8e5a57e4a70bfe46`, `committer_date=2026-12-15T02:12:25Z`, repairing PR `#4297` head `0be2a916056febb4540f139b0ff70f8b57419af5`).

Summary of changes:
- `custom_components/heatpump_optimizer/payload.py`:
  - Declares `HybridSource` and `HybridSourceView` `TypedDict`s inherited by `Payload`, resolving `typeddict-item` errors and clearing `untyped_payload_keys`.
- `custom_components/heatpump_optimizer/hybrid_source.py`, `custom_components/heatpump_optimizer/wood_fuel.py`, `custom_components/heatpump_optimizer/topology.py`, `custom_components/heatpump_optimizer/coordinator.py`:
  - Publishes optional `hybrid_source` payload block via `view_from_parts` and `coordinator_payload` (`status`, `refusal`, `freeze_reason`, `space_learning_frozen`, `available`, `availability_reason`, `enabled`, `manual`, `cost_per_kwh`, tank-temp derated `pump_heat_cost`, `cheaper_steps`, `cheaper_hour_count`, `cheaper`, `step_cheaper`, `planned_source_kwh`, `planned_pump_heat_kwh`, `fuel_cost`, `source_alone_cost`).
  - Publishes D7 refusal reasons (`hybrid_needs_valve`, `hybrid_direct_slab`, `hybrid_two_tank`, `hybrid_slab_shunt`, `hybrid_with_wood`) via `hybrid_source.refusal` (this re-cut; `topology.py` calls it) and `freeze_reason="refused_unmodelled"` (`9cdf6c3d`) when a stored mode on a refused layout keeps the switch enabled and source available.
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
  - Adds `n6` and `dr3-loop` harness prints plus targeted P3c, carry, and null-control checks; registers `hybrid_source.coordinator_payload` in `_egb3_resolve` and `_egb3_slice_producers`; regenerates `D6/claims.{json,md}`; updates `tests/mutation_ledger/killed_by/` (`47` added, `5` renamed, `1` deleted vs `origin/main`).

## Mutation proof

Re-taken at this re-cut (`tools/audit/seat/mutant_run.py --spec`, copy-tree; `SURVIVED NULL` is the unedited copy green, the null control):
- `--cmd "env PYTHONPATH=tests/hastub python3 tests/features_model.py"`, the round note's probe spec (`vacuous_probe.py --spec-out`): `SURVIVED NULL`; KILLED `coordinator.py:8035 LINE_REVERT`, `coordinator.py:11044 LINE_REVERT` (at the bot's merge these are `coordinator.py:8033` and `:11041`; re-taken at this head with the same `--cmd`: `SURVIVED NULL`, KILLED `coordinator.py:8033 LINE_REVERT`, KILLED `coordinator.py:11041 LINE_REVERT`), `hybrid_source.py:137 LINE_REVERT` (`flags_of`), `hybrid_source.py:162 LINE_REVERT` (`observed`), `wood_fuel.py:705 LINE_REVERT`, `wood_fuel.py:708 LINE_REVERT` (6 of 6).
- `--cmd "env PYTHONPATH=tests/hastub python3 tests/features_surface.py"`, hand spec: `SURVIVED NULL`; KILLED `sensor.py:1728 LINE_REVERT`, `sensor.py:1729 LINE_REVERT`, `sensor.py:1730 LINE_REVERT` (`SpaceHeatingPlanSensor.extra_state_attributes` restored to main's three lines), and the deletion of the added `"hybrid_source",` line in `_PlanSensorBase._unrecorded_attributes` (4 of 4).
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (`0 new unpinned site(s)`).
- Round note probe: `python3 vacuous_probe.py --repo . --head HEAD --base b07ba1e0a4 --body BODY.md`: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (9 line revert(s), 0 hand-owed)` (null control: the same run with an empty body prints `FAIL ... C 9`).

Of the earlier head: `hybrid_source.py:352 CMP_BOUND` killed by `tests/features_model.py` (probe PROOF line at `62f9d65a`; the line number is of that head).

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

### Re-taken at this re-cut (head `58fbdc248c` or its production-identical parents)

- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 223 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 696 FEATURE CHECKS (surface) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` (with the two checks before they moved): `ALL 3107 ENTITY CHECKS PASSED`, 1297 s.
- `python3 tests/structure.py`: before the re-record, `FAIL max_class_loc 7491 > 7486`, `FAIL module_excess_loc 21600 > 21571` (and `class_excess_loc` 16591 > 16586); after, `STRUCTURE RATCHET PASSED`. Per module (`structure.py`'s `module_excess`): `sensor.py` 1067 -> 1091, `coordinator.py` 9129 -> 9132, `topology.py`, `hybrid_source.py`, `wood_fuel.py`, `payload.py` 0 -> 0 (each under the 2000-line limit).
- `python3 tools/audit/archscore/score.py --diff b07ba1e0a4`: `Architecture score: dS +0.0000 NULL`.
- `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

### Roster carries (`R11-OUTSIDE-HYBRID-SOURCE-P3C`)

- Carry 0 (`2c593fbb`, `r11-outside-thermal-price`): addressed in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `custom_components/heatpump_optimizer/hybrid_source.py`, and `custom_components/heatpump_optimizer/coordinator.py`; third price-panel series (`heat_source` reading `heat_source_price` on `space_plan.forecast`) is hidden by default with `chipNeedsData` and draws only once cost exists (`tests/card.mjs`, `tests/features_plan.py`).
- Carry 1 (`ee78bfbf`, `#4202`): addressed in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` and `custom_components/heatpump_optimizer/payload.py`; `heat_source` shares the price panel's `heat_unit` axis with `heat_space` and `heat_dhw` and defines `series.heat_source` / `series.heat_source_note` in all 6 languages (`tests/card.mjs`, `docs/dashboard-card.md`).
- Carry 2 (`3208b3ea`, `R11-SEAM-product-text`): verified already on `origin/main` (`3208b3ea01e2e40b661d2b6bec990a31bb97fcd1` is an ancestor of `origin/main`) in `custom_components/heatpump_optimizer/topology.py` for radiator lower-zone labels (`valve_upper_direct_slab`, `slab_shunt`) with `floor` null control (`tests/features_surface.py`).
- Carry 3 (`e0286625`, `r11-outside-hybrid-source-p3b`): addressed in `custom_components/heatpump_optimizer/hybrid_source.py`, `custom_components/heatpump_optimizer/sensor.py`, and `custom_components/heatpump_optimizer/topology.py`; D7 layout refusal reasons (`hybrid_needs_valve`, `hybrid_direct_slab`, `hybrid_two_tank`, `hybrid_slab_shunt`, `hybrid_with_wood`) are published on `hybrid_source` payload, `HybridSourceSensor` attributes, `describe_setup`, and `render_text_summary` (`tests/entities.py`, `tests/features_model.py`, `tests/features_surface.py`).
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

- At `7679b3c3d3` (the pre-merge head) the non-green checks are `budget-raise-gate / budget-raise-gate` (the deliberate raise, `## Raise justification`), `gate` and `tests / nightly-status`; none is in the set `merge_train.py owed-reds` prints (`tests / mutation`, `tests / typing`, `validate / validate-hacs`), so none is owed. The head was `DIRTY`, the reason for this merge.
- `tests / fast (3.14)` at `0ceb468b4b` (`3/4` shard): this PR's, from main's #4308 signature change; repaired at this head (`## Head`). Cheaper detector: none further — the merge-main bot's commit is the first tree holding both the block and the new signature, and `fast` is the first check run on it.
- `tests / mutation` at `0ceb468b4b`: `MUTATION TABLE INCONCLUSIVE` (`the baseline is already red in tests/features_model.py`, the same `TypeError`), then `MUTATION TABLE BREACHED` (`3 survivor(s) of 4 evaluated = 75.0%, cap 20.0%`) with that driver out of the baseline. All three survivors are killed at this head by a driver the crash removed, each mutated by hand on the head tree: `hybrid_source.py:324 BOOLOP` (`and` -> `or`): `tests/features_model.py` exit 1, `IndexError: list index out of range` (the `_p3c_unit_edges` `_cops_at_tank` arm with a short `buffer_temp_trajectory`); `hybrid_source.py:406 CMP_BOUND` (`>` -> `>=`): `tests/features_model.py` exit 1, `1 of 230 FEATURE CHECKS (MODEL SEAM) FAILED`; `sensor.py:1730 RETURN_DEL`: `mutant_run.py --probe --diff <merge-base>...HEAD --mutant 'custom_components/heatpump_optimizer/sensor.py:1730 RETURN_DEL' --cmd "env PYTHONPATH=tests/hastub python3 tests/features_surface.py"` prints `PROOF ... killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. The unmutated head is the null control: `tests/features_model.py` exit 0, `ALL 230 FEATURE CHECKS (MODEL SEAM) PASSED`. Same cause as `fast`; no separate detector.
- `tests / coverage-ratchet` at `0ceb468b4b`: `Unable to download artifact(s): Artifact not found for name: coverage-json`, because `tests / coverage` was cancelled in the same run after `fast` failed; it reads no verdict of its own. Downstream of the `fast` red above; no separate detector.
- `budget-raise-gate / budget-raise-gate` at `0ceb468b4b`: the deliberate raise under `## Raise justification`, unchanged by this head.
- `tests / nightly-status` at `0ceb468b4b`: outside the set `merge_train.py owed-reds` prints; not owed.
- At `a44999271039934161e2517402517e56082cd426`: `merge_train.py classify` reads `GREEN ... red: none` (verdict/4297 evidence); none owed. The entries below are of earlier heads.
- `budget-raise-gate / budget-raise-gate` at `58fbdc248c` and `0a1d7f0cad` (`412c2ba226` plus the merge-main bot): red by design until the raise is approved, on the three caps raised in `tests/structure_budgets.json` (`class_excess_loc` 16588 -> 16591, `max_class_loc` 7488 -> 7491, `module_excess_loc` 21573 -> 21600). It is the raise this re-cut records deliberately, answered under `## Raise justification` (mandate 7761231887, scope all). No cheaper detector exists: `tests/structure.py` flagged it locally before the push, and the gate is the approval step itself.
- At `149895bb` the only non-green check is `tests / nightly-status` (failure), which is outside the set `merge_train.py owed-reds` prints; not owed.
- `arch-score / arch-score` at `efcad4f418`: regressed `untyped_payload_keys`, `coord_footprint`, `params_over_10`, `private_cross_module`, `literal_clone_copies`, and `computed_attr_access` (`dS -7.6174`). Repaired via `HybridSource`/`HybridSourceView` `TypedDict`s in `payload.py`, promoted public helpers in `wood_fuel.py`, direct attribute reads, 9-parameter `view_from_parts`/`coordinator_payload`, `_planned_pump_kwh`/`_fuel_cost` extraction, and `coordinator.py` statement consolidation (`Architecture score: dS +0.0000 NULL`).
- `tests / arch-instrument` at `0be2a91605`: unlisted `params_over_10` entries `hybrid_source.coordinator_payload` and `hybrid_source.view_from_parts`. Repaired by tightening both functions to 9 parameters (`ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`).
- `tests / typing` at `efcad4f418` and `0be2a91605`: 2 `typeddict-item` errors in `coordinator.py`. Repaired by declaring `HybridSource` and `HybridSourceView` in `payload.py` (`ALL 9 typing-ruler checks PASSED`).
- `tests / fast (3.14, 1/4)` at `efcad4f418` and `0be2a91605`: `tests/entities.py` `EG-B3` unresolved `hybrid_source.coordinator_payload` and entity/metadata table counts. Repaired by registering `hybrid_source.coordinator_payload` in `_egb3_resolve` and `_egb3_slice_producers` and aligning `_build_data_dict`.
- `tests / fast (3.14, 2/4)` and `tests / fast (3.14, 4/4)` at `efcad4f418` and `0be2a91605`: `tests/harness_headers.py` failed on stale `dev/audit/rounds/round4/D6/claims.{json,md}` (`C85`, `C115`). Repaired by regenerating and committing `D6/claims.{json,md}` (`ALL 112 HARNESS HEADER CHECKS PASSED`).
- `tests / fast (3.14, 3/4)` at `efcad4f418` and `0be2a91605`: `tests/guard_pins.py` failed on `R11-SEAM-cycle-reporting-p2 4498461f valve hold schedule` and non-weakref coordinator lookups in `hybrid_source.py`. Repaired by guarding weakref lookups with shared defaults in `flags_of`/`observed` and passing `ctx._config` `EntryConfig` in `_whatif_solve` (`ALL 602 GUARD PIN CHECKS PASSED`).
- `tests / coverage-ratchet` at `efcad4f418` and `0be2a91605`: repaired `_whatif_solve` `EntryConfig` crash (`AttributeError` on overridden dict), verified `python3 tests/coverage_ratchet.py` (`COVERAGE RATCHET PASSED`, `pragmas 10 <= 10`).
- `tests / replay` at `efcad4f418` and `0be2a91605`: merged `origin/main` and verified `replay_draws.py interleave` (`medians pre 2.01085 post 1.97615; post/pre 0.9827`) and `tests/replay.py --one tests/replay/synthetic-dhw-only.json` (`cpu_ratio 1.8987 <= 2.084`, `loop_cpu_ratio 0.1509 <= 0.1527`).
- `tests / closures` at `efcad4f418`: at this re-cut `topology.py` imports `hybrid_source`, and `tests/stress.py`'s closure is re-derived with `--single` (`## Head`).
- `tests / nightly-status`, `pr-contract / pr-contract`, and `gate` at `efcad4f418` and `0be2a91605`: cleared by merging `origin/main`, updating `## Head`, documenting all prior red checks, pruning stale mutation pins, pinning new mutant sites, and verifying `prepr.sh`.

## Raise justification

`class_excess_loc` 16588 -> 16591, `max_class_loc` 7488 -> 7491, `module_excess_loc` 21573 -> 21600 against main's budgets (`python3 tests/structure.py --record --allow-regression=...`, reason in commit `085a70bce7`), under mandate 7761231887 (scope all). The growth is the feature: `HybridSourceSensor` and its registration plus the space plan's `hybrid_source` attribute (`sensor.py` +24) and three one-line delegations to `hybrid_source` in the coordinator class (+3).

Payments tried: line joins of untouched code (refused at review, undone), the refusal table hosted in `wood_fuel.py` (moves no budget, refused at review, undone), `HybridSourceSensor` moved out of `sensor.py` (a mechanical split, not taken), the coordinator's three delegation lines folded further (already one call each, not taken). Each:
- Joining lines of untouched code in `coordinator._whatif_solve` and `sensor.py` (the earlier head's payment): refused at review as no improvement; undone; score dS +0.0000 at this head without them.
- Hosting the refusal table in `wood_fuel.py`: moves no budget (`wood_fuel.py`, `hybrid_source.py`, `topology.py` all contribute 0 to `module_excess_loc`), and refused at review as one concept in two owners; undone.
- Moving `HybridSourceSensor` out of `sensor.py`: the HA sensor platform's entities live in `sensor.py`; a move to another module is the mechanical split `fixer.md` step 17 refuses. Not taken.
- Folding the coordinator's `source_field`, `coordinator_payload` and what-if `source` lines further: each is already one call into `hybrid_source`, which owns the computation. Not taken.

Architecture score: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff b07ba1e0a4`)

## Forward-carry

- Destination: `dev/programme/rosters/wave-r11-groups.json`, group `R11-OUTSIDE-HYBRID-SOURCE-P4`'s brief (the relay folds it; this seat does not write the roster). The pump heat cost on `hybrid_source.pump_heat_cost`/`step_cheaper` is priced at the pump's COP at the planned tank temperature, while `space_plan.forecast`'s `heat_price` uses `result.space_cop`, so the sensor and the chart can disagree on which source is cheaper on a step (reviewer finding, verdict/4297 `e6ec7cbf94`; not measured here). Carry: R11-OUTSIDE-HYBRID-SOURCE-P4

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none





