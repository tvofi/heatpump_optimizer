Drop the direct-slab summed-loss branch in `valve_flow_set` and the matching bypasses in `ThermalModel.flow_target_for_indoor` (design `819eae91ebd7`, approved `5de7b8d89d`, section 4 part 3), stacked on `97df6db202d8` (`handoff/r12-one-engine-p2`, merge-base with `origin/main` at `ab7f45c2ad69`; `origin/main` at `5611498b4ebc`).

## Head

`029f288512fc7d3a8eeca5d76cac00136ea8eb4a`

(Parent commits: `d562df30d071ca9a1040e3032d3d7ea7aa4046e8` keeping bypassing zone groups on `nzone_flow_set` and restoring docstring budgets; `01808f99c11c70da77e351c45655c6682aff1b68` dropping the direct-slab branch and adding `dev/audit/harnesses/r12_direct_slab_curve.py`; `029f288512` re-keys only `tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.60333f05~2.json` from `~3.json` so the remaining `else:` guard matches the post-removal inventory.)

### Rules and constants changed

- Dropped `elif p.slab_fed_direct:` in `custom_components/heatpump_optimizer/valve_store.py` (`valve_flow_set`): previously summed upper and lower losses and passed unweighed `room_heat_kw[0] + room_heat_kw[1]` to `mixing_valve.flow_setpoint`; now all two-zone valved installs use the steady `_two_zone_rates` zone law.
- Dropped `and not p.slab_fed_direct` in `custom_components/heatpump_optimizer/thermal_model.py` (`ThermalModel.flow_target_for_indoor`): keeps `coordinator.py` (`smart_write`), `sysid.py` (`_valve_regulates`), and `flow_lift.py` (`curve_supply_temp`) on the same curve.
- Dropped `and not zone_bypasses_valve(p)` in `ThermalModel.flow_target_for_indoor`: keeps valid `CONF_ZONE_GROUPS` installs with a bypassing group on `nzone_flow_set`, matching `_valve_draw_circuits` and `zone_physics`.
- Shortened `flow_target_for_indoor` docstring to two lines to stay within `class_excess_loc` (`15515`) and `module_excess_loc` (`19947`). Updated `valve_flow_set` docstring to state that a direct slab matches the curve only while the tank stands there.
- Deleted stale mutation ledger entries for removed/rewritten lines (`BOOLOP.b2545d99`, `GUARD_OFF.b2545d99`, `GUARD_OFF.809200dc`, `GUARD_OFF.ed2b88db`), and re-keyed `valve_flow_set.GUARD_OFF.60333f05~3.json` to `valve_flow_set.GUARD_OFF.60333f05~2.json` (`60333f05#2`).
- Rules added: none. Constants added: none. Budget raises: none.

### Callers checked

- `valve_flow_set`: `thermal_model.py` (2 sites), `valve_store.py` (4 sites).
- `flow_target_for_indoor`: `flow_lift.py:124`, `sysid.py:334`, `coordinator.py:6871`.
- `zone_bypasses_valve`: still used in `flow_meter.py:254`, `valve_store.py:713,901`, `thermal_model.py:411,695`.

## Mutation proof

Run via `tools/audit/seat/mutant_run.py --probe --diff 97df6db202d8407eccdf1c917e0003940bc45a38...HEAD`:

- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3167 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit` (driven via `tools/audit/seat/features_block.py` over `# R11-SEAM-two-zone-slab (#3713):` to `# R11-VALVE-REFERENCE (carries 0, 1):`, rc=0).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3165 LINE_REVERT: killed by dev/audit/harnesses/r12_direct_slab_curve.py, which the diff changed; green on the head and on an inert edit` (driven via `dev/audit/harnesses/r12_direct_slab_curve.py parity 0/1 56,57,58`, rc=0).

Manual mutants in a `git archive HEAD` temp copy:

- Restoring `elif p.slab_fed_direct:` in `valve_store.py`: `features_block.py` (`# R11-SEAM-two-zone-slab (#3713):` block) exited rc=1 (`1 of 4 FEATURES BLOCK FAILED`: `two-zone valve curve: unvalved keeps its bits; direct slab uses the zone curve`).
- `valve_store.py:314 GUARD_OFF` (`if False:` on `if room_heat_kw is not None:`): `tests/features_surface.py` exited rc=1 (`2 of 1327 FEATURE CHECKS (surface) FAILED`: room heat relief check and group-vs-legacy parity check), confirming the re-keyed `valve_flow_set.GUARD_OFF.60333f05~2.json` (`60333f05#2`).

## Null control

- Across all `tests/plant_cells.py` installs at `(-15.0, -5.0, 5.0)` C outdoor x `(20.0, 22.0)` C target: `direct=168` evaluations (28 active direct-slab installs x 6 points) moved onto the zone-law curve; `null=5784` non-direct-slab evaluations (964 installs x 6 points) matched the summed-loss-free pre-change formula and `flow_target_for_indoor` to the bit (`bad=0`).
- `nzone_active=True` bypassing null rows (`56`, `57`, `58`) in `dev/audit/harnesses/r12_direct_slab_curve.py run` (5 price-jitter variants, both plants, both arms): `in old`, `in new`, and `each in its own` all gave `+0.0000` (`equal`), and excluding `cpu` timing every field matched to the bit (`all_equal_excl_cpu=True` for rows 56, 57, and 58).
- `tests/features.py` `direct_flow_carnot` keeps its exact pre-change bits `(30.142857142857146, 35.85714285714286, 41.57142857142857)`.

## Figures

### D12 combination matrix and 25 Dec one-number independent-plant rule

Command: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_direct_slab_curve.py run <out.jsonl> 0/1 5 <rows>` (5 price-jitter variants per row, 5-day settled start, 30 s independent plant, both plans played in one plant) then `read`.
Parity check: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_direct_slab_curve.py parity` -> `parity: rows=59 nzone=3 legacy=56 mismatches=0`.

18-row D12 covering matrix (all 8 `dhw=none` rows `0..7` covering `buffer` in `{absent, probe only, small, large}` x `{original manual, drawn smart_read/smart_write}`; `dhw=separate` rows `9, 15`; `dhw=separate + wood coil` row `19`; `combi internal_coil` row `25`; `combi tank_in_tank` row `35`; `combi external_station` row `41`; `combi custom` row `49`; and all 3 `nzone` bypass null rows `56, 57, 58`):

- `in new` (one plant holding both plans): `12 better, 6 equal, 0 worse`; sum old `2965.18`, `new - old -609.914`, cold K.h `0.106 / 0.204`.
- `in old`: `5 equal, 13 worse, 0 better`; sum old `1926.36`, `new - old +843.823`, cold K.h `0.152 / 0.471`.
- `each in its own` (two different curves/plants; relevant only where the product writes the curve): `5 better, 5 equal, 8 worse`; sum old `1926.36`, `new - old +428.901`, cold K.h `0.152 / 0.204`.

| row | house | valve | curve at -15, old / new | plant | old | new - old | spread old / new | cold K.h old / new | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 0 | `valve_upper_direct_slab` dhw=none buffer=absent | manual | 27.89 / 29.44 | in new | 40.532 | -0.1367 | 0.0241 / 0.1476 | 0.00 / 0.00 | equal |
| 1 | `valve_upper_direct_slab` dhw=none buffer=absent (drawn) | smart_write | 28.7 / 31.57 | in new | 40.668 | -0.4050 | 0.0732 / 0.0274 | 0.00 / 0.00 | better |
| 2 | `valve_upper_direct_slab` dhw=none buffer=probe only | manual | 27.89 / 29.44 | in new | 72.867 | -1.3472 | 0.1179 / 0.0629 | 0.00 / 0.00 | better |
| 3 | `valve_upper_direct_slab` dhw=none buffer=probe only (drawn) | smart_read | 28.7 / 30.17 | in new | 99.376 | -4.7320 | 1.8646 / 0.1015 | 0.01 / 0.12 | better |
| 4 | `valve_upper_direct_slab` dhw=none buffer=small | manual | 27.89 / 29.44 | in new | 72.603 | -1.1754 | 0.1772 / 0.0981 | 0.00 / 0.00 | better |
| 5 | `valve_upper_direct_slab` dhw=none buffer=small (drawn) | smart_read | 31.14 / 34.9 | in new | 62.829 | -3.4922 | 0.0221 / 0.0642 | 0.00 / 0.00 | better |
| 6 | `valve_upper_direct_slab` dhw=none buffer=large | manual | 27.89 / 29.44 | in new | 80.559 | -0.9205 | 0.7082 / 0.1282 | 0.00 / 0.00 | better |
| 7 | `valve_upper_direct_slab` dhw=none buffer=large (drawn) | smart_read | 31.14 / 33.4 | in new | 83.564 | -3.0023 | 0.2480 / 0.2239 | 0.00 / 0.00 | better |
| 9 | `valve_upper_direct_slab` dhw=separate buffer=absent (drawn) | smart_write | 27.4 / 29.7 | in new | 42.418 | -0.1791 | 0.0520 / 0.0230 | 0.00 / 0.00 | better |
| 15 | `valve_upper_direct_slab` dhw=separate buffer=large (drawn) | smart_read | 28.54 / 30.97 | in new | 339.835 | -199.7118 | 22.8782 / 0.2068 | 0.01 / 0.00 | better |
| 19 | `valve_upper_direct_slab` dhw=separate+wood coil buffer=probe only (drawn) | smart_write | 28.7 / 28.97 | in new | 136.009 | -0.5973 | 0.2251 / 0.1923 | 0.00 / 0.00 | better |
| 25 | `valve_upper_direct_slab` dhw=combi internal_coil buffer=absent (drawn) | smart_write | 27.4 / 28.14 | in new | 38.405 | +0.0679 | 0.2014 / 0.4412 | 0.00 / 0.00 | equal |
| 35 | `valve_upper_direct_slab` dhw=combi tank_in_tank buffer=probe only (drawn) | smart_write | 28.54 / 29.62 | in new | 70.681 | -0.5665 | 0.9699 / 0.6141 | 0.00 / 0.00 | equal |
| 41 | `valve_upper_direct_slab` dhw=combi external_station buffer=absent (drawn) | smart_write | 29.84 / 32.59 | in new | 1147.456 | -211.5737 | 44.7941 / 1.7823 | 0.00 / 0.00 | better |
| 49 | `valve_upper_direct_slab` dhw=combi custom buffer=absent (drawn) | smart_read | 28.54 / 31.61 | in new | 363.980 | -182.1423 | 63.1372 / 2.5931 | 0.00 / 0.00 | better |
| 56 | `nzone bypass 2g (two_zone off)` | smart_write | 30.03 / 30.03 | in new | 91.996 | +0.0000 | 0.6771 / 0.6771 | 0.04 / 0.04 | equal |
| 57 | `nzone bypass 3g (two_zone off)` | smart_write | 29.21 / 29.21 | in new | 89.526 | +0.0000 | 0.8488 / 0.8488 | 0.00 / 0.00 | equal |
| 58 | `nzone bypass 2g (two_zone on)` | smart_write | 30.03 / 30.03 | in new | 91.877 | +0.0000 | 0.7455 / 0.7455 | 0.04 / 0.04 | equal |

Note on row 41 (`each in its own`): `smart_write` row 41 has `in new: better` (`1147.456 -> 935.882`, `-211.5737`), while `each in its own` shows `564.783 -> 935.882` (`+371.0992`, `bill` `123.90 -> 130.32`, `cold_kh=0.0`, `hot_kh=0.0`, `dhw_min_c` `38.57..39.54`). The other 5 non-null `smart_write` rows in `each in its own` are 3 better (`1`: `-0.4781`, `9`: `-0.2014`, `19`: `-0.7803`) and 2 equal (`25`: `+0.1602`, `35`: `+0.7063`). Remaining 41 of 59 rows (`dhw`/combi repeats of the tested axes) and `follow` were not run on this pass due to single-command runtime limits; `combi` rows are also superseded by `R12-OWNER-COMBI-LAYERED` per design section 5.

Unread keys reported by `read` (entities or defaults that change nothing in the solver): `['buffer_tank_temp_entity', 'dhw_combi_tank_type', 'internal_gains', 'lower_floor_emitter', 'pv_enabled', 'room_source_a_kind', 'room_source_a_surface_entity', 'room_source_a_zone', 'two_zone_mode', 'upper_floor_emitter']`.

### Scoped checks

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (rc=0; all 24 budgets ok, `class_excess_loc 15515 <= 15515`, `module_excess_loc 19947 <= 19947`, `dead_methods=0`, `dead_top_level_symbols=0`, `seam_cut_total=402`).
- `python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (rc=0, mypy `2.4.1`, `homeassistant-stubs 2026.9.3`).
- `python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=24 void=1 failed=0` (rc=0).
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 694 FEATURE CHECKS (MODEL SEAM) PASSED` (rc=0).
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 1327 FEATURE CHECKS (surface) PASSED` (rc=0).
- `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude <tz_prelude> "# R11-SEAM-two-zone-slab (#3713):" "# R11-VALVE-REFERENCE (carries 0, 1):"`: `ALL 4 FEATURES BLOCK PASSED` (rc=0). Full `tests/features.py` (recorded runtime 1437 s) exceeded the 600 s single-command limit on this host.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok` (rc=0).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `37 file(s) with a push site, 14 guarded, 7043 line(s) added since ab7f45c2ad69 judged, 0 refused` (rc=0).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-one-engine-p3 --commits HEAD --over 97df6db202d8407eccdf1c917e0003940bc45a38 --strict`: rc=0.

## Architecture score

Measured via `tools/audit/archscore/vector.py` + `score.py --report` comparing `97df6db202d8407eccdf1c917e0003940bc45a38` vs `d562df30d071ca9a1040e3032d3d7ea7aa4046e8` across 14 of 15 jobs (23 of 24 metrics; `029f288512` modifies only `tests/mutation_ledger/`):

- `Architecture score: dS +0.0000 NULL`
- `not measured on one side: hub_solve_writes` (timed out past 60 s per-job / 600 s full `--diff` on this host; P3 edits only pure curve functions in `thermal_model.py` and `valve_store.py`, touching no config hubs).
- All 23 measured metrics unchanged (`card_clone_copies=87`, `card_dead_definitions=0`, `card_rule_copies=39`, `computed_attr_access=26`, `coord_footprint=2479`, `coordinator_multiassigned_attrs=96`, `coordinator_private_reach=2`, `dead_members=0`, `duplication_copies=2`, `family_orphan_overrides=0`, `family_splits=0`, `import_cycle_modules=0`, `layer_violations=2`, `literal_clone_copies=88`, `params_over_10=7`, `private_cross_module=7`, `public_unused=0`, `reflective_writes=10`, `shape_copies=21`, `shared_inplace_writes=2`, `unread_private_globals=0`, `untyped_payload_keys=0`, `unused_boundary_imports=0`).

## Unpinned sites

Against `97df6db202d8` (`PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base 97df6db202d8407eccdf1c917e0003940bc45a38`), 3 added lines await `mutation-autofix` pinning (`valve_store.py:314 GUARD_OFF` was restored by re-keying `60333f05~2.json` in `029f288512`):

- `custom_components/heatpump_optimizer/thermal_model.py:3165 BOOLOP`: `if p.nzone_active and p.mixing_valve_mode in mixing_valve.THROTTLING_MODES:` — pin via `mutation-autofix` (covered by `tests/features_model.py` and `r12_direct_slab_curve.py parity`).
- `custom_components/heatpump_optimizer/thermal_model.py:3165 GUARD_OFF`: same line — pin via `mutation-autofix` (proven killed under `LINE_REVERT` above).
- `custom_components/heatpump_optimizer/thermal_model.py:3167 GUARD_OFF`: `if p.mixing_valve_mode in mixing_valve.THROTTLING_MODES:` — pin via `mutation-autofix` (proven killed under `LINE_REVERT` above).

## Red checks

- `tools/audit/check_scopes.py --repo .`: `FAIL D5 mode=cells seats=10 ... over ledger.max_units 4500: s10 holds 4522 units` (rc=1). Pre-existing at base `97df6db202d8` (`check_scopes.py --repo . --ref 97df6db202d8407eccdf1c917e0003940bc45a38` reports the identical `s10 holds 4522 units`). Cheaper detector: already exists (`check_scopes.py`).
- `tests/mutation_table.py --base 97df6db202d8407eccdf1c917e0003940bc45a38 --max 0`: P3's stale pin (`valve_store.py:valve_flow_set GUARD_OFF 60333f05#3`) was fixed in `029f288512`. Remaining 30 stale pins (`28` on `origin/main` side + `valve_store.py:direct_limits RETURN_DEL d67a188b`, `valve_store.py:step_two_zone_excess GUARD_OFF b8a46337`) are inherited from `97df6db202d8` (`handoff/r12-one-engine-p2`, untouched by P3).
- `tools/pr/ci_predict.py --base origin/main` (`5611498b4ebc`): stacked branch `97df6db202d8` is 235 commits ahead of merge-base `ab7f45c2ad69` while `origin/main` moved 426 commits ahead. Predicts merge conflicts in 12 files (`comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `optimizer.py`, `slot_drivers.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py` — none in `valve_store.py` or `thermal_model.py`), 1 under-scoped closure (`published_plan.py`, from `97df6db202d8`), and the 30 inherited stale pins above. Not resolved on P3 because parent `handoff-wip/r12-one-engine-p2` (`dec0130417`) is itself blocked awaiting repaired `R12-SIMPLIFY-P08` and owner ruling.
- `tests/golden/claimed_drift.txt`: left untouched on P3 (no solver golden capture run here; `valve_upper_direct_slab` already carries `R12-SEAM-solver-tank-credit` and `R12-SIMPLIFY-P08` claims on `97df6db202d8`).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
