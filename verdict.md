Fix review: blocked 3c285eac260128bc8b6c4408a8900382a870a7db merge-regression: merge 5740f2bb38 drops R12-SIMPLIFY-P08 and part of P14/P09 while leaving tests split across Batch Q-AG r2 and I-2 r5
bus-nonce: 368bc09c73d604ba

Round: 6 (Batch I-2 r6; past round 4, so a re-cut is owed per fix-review.md).

## Topology and join status

- Batch I-2 r6: `3c285eac260128bc8b6c4408a8900382a870a7db`
- Batch Q-AG r2: `f9c868602598706976a4755bc5451708dc9a0ff0`
- origin/main: `b1664ef07e3fa44f15db86339a46a1a063e71bfd`
- Merge-base of both branches with origin/main: `267af13547f9ff708e93c209b5fc5abacd93abd5`.
- `f9c8686025` (Batch Q-AG r2) is an ancestor of `3c285eac26` (Batch I-2 r6). I-2 r6 adds three commits onto Q-AG r2:
  - `5740f2bb38`: merge of `handoff/r12-batch-i2-simplify-r5` (`44adbec68b`) onto `f9c8686025`
  - `231157d909`: `tests/structure_budgets.json` `module_excess_loc 19622 -> 19619`
  - `3c285eac26`: `tests/features_plan.py:12354` `choice_repairs -> stored_repairs`
- Because Q-AG r2 is an ancestor of I-2 r6, the trial join of Q-AG r2 and I-2 r6 is `3c285eac26` itself. Joining either branch with `origin/main` (`b1664ef07e`) fails `git merge-tree --write-tree` (RC=1) with content conflicts on four paths (`ev/merge_tree_main_i2-r6.txt`, `ev/merge_tree_main_qag-r2.txt`):
  - `custom_components/heatpump_optimizer/dhw_planner.py`
  - `custom_components/heatpump_optimizer/optimizer.py`
  - `tests/features_plan.py`
  - `tests/mutation_survivors.json`
  (`tests/closures.json` auto-resolved via `LEDGER-MERGE`.)
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: untouched vs `267af13547` on both branches.
- `dev/governance/roles/` diff vs `origin/main`: empty.

## Blocking findings (code, tests, harness)

1. **R12-SIMPLIFY-P08 silently dropped in `5740f2bb38`, while tests took I-2 r5's P08 hunks.**
   - `optimizer.py`, `dhw_charges.py`, `dhw_planner.py`, and `zone_solver.py` have zero diff from Q-AG r2 (`f9c8686025`).
   - `optimizer.py` still defines `_with_group_continuation` (lines 265, 1691, 3766, 5699) and `_thermostat_demand_single` (lines 1218, 1281); `_breach_price_share` is absent; `_with_continuation` (line 1689) still returns `sorted(moved, key=pair[0])[:_CONTINUATION_KEPT]` instead of keeping unmoved starts (`ev/i2-r6_repros.txt`).
   - Meanwhile `tests/features.py` took I-2 r5's hunks (lines 49625-49700 asserting zone-curve values for `install direct slab` and importing `zone_solver.demand_terms`; line 72253 asserting `2 + len(_f21_given)` starts from `_with_continuation`; line 74182 reading `opt._breach_price_share`; line 87943 setting `dhw_power_schedule = []`), and `tests/optimality.py` took I-2 r5's hunks.
   - Carry: R12-SIMPLIFY-P08

2. **R12-SIMPLIFY-P14 broken across production and tests in `5740f2bb38`.**
   - `entry_config.py` replaced `number_repairs`, `choice_repairs`, and `repaired_numbers` with `stored_repairs` and `repaired`; `const.py` removed `OPTIMIZATION_MODE_STATES`; `button.py` removed `DebugFinalizeButton.entity_registry_enabled_default` (`README.md` and `dev/audit/rounds/round4/D6/claims.py` updated 21 -> 20 disabled entities).
   - `tests/features_model.py` fails (RC=1) at line 1768: `AttributeError: module 'heatpump_optimizer.entry_config' has no attribute 'number_repairs'. Did you mean: 'stored_repairs'?` (`ev/i2-r6_features_model.txt`).
   - `tests/entities.py` kept Q-AG r2 verbatim: line 18707 raises `ImportError: cannot import name 'number_repairs'`, lines 18778-18779 call missing `repaired_numbers`, lines 32198 and 32312-32313 read missing `const.OPTIMIZATION_MODE_STATES`, lines 14942 and 53685 assert `DebugFinalizeButton` is disabled by default (21 disabled entities), and line 50794 keeps `async_migrate_entry` warning count 3 instead of 2 (`ev/i2-r6_repros.txt`).
   - `assistant.py` kept Q-AG r2 verbatim (zero diff from `f9c8686025`): line 576 still calls `_same_value` (returns `False` for `(1.0, "1.0")` and raises `OverflowError: int too large to convert to float` on `(10**400, 1)`), while `const.same_setting` returns `True` and `False` respectively (`ev/i2-r6_repros.txt`). `tests/assistant.py` passes all 217 checks only because it asserts `const.same_setting` directly (`ev/i2-r6_assistant.txt`).
   - `open_meteo.py:542` (carried from P14) turns `NaN` humidity into `0.0` (`min(100.0, max(0.0, float("nan"))) == 0.0`, `isnan=False`, `ev/i2-r6_repros.txt`), and `tests/debug_collect.py` dropped the NaN-preservation check.
   - Carry: R12-SIMPLIFY-P14

3. **Additional test/production splits created by `5740f2bb38`.**
   - `tests/features_surface.py` took I-2 r5 hunks against Q-AG r2's `learner_progress.py` and `zone_physics.py`: line 1786 raises `AttributeError` on missing `learner_progress._split_rows` (only `_group_rows` exists); line 10933 raises `AttributeError: 'StepOperators' object has no attribute 'phi'` (`StepOperators` fields are `s_inv, alpha, k_slab_eff, beta, c_air, u_eff, is_slab, dt_hours`) (`ev/i2-r6_repros.txt`).
   - `off_restore.py` took I-2 r5's P12 rewrite (removes `EVENT_HOMEASSISTANT_STOP` listener; calls `entry.async_create_task`), while `tests/features_actuation.py` kept Q-AG r2 verbatim (line 7598 still tests the stop-event listener and passes `jobs=`).
   - `valve_store.py` removed the `elif p.slab_fed_direct:` branch (P09 partial) while `optimizer.py` and `thermal_model.py` stayed at Q-AG r2.
   - Carry: R12-BATCH-I2-R6

4. **Conflict with `origin/main` (`b1664ef07e`).**
   - Both `3c285eac26` and `f9c8686025` conflict with `origin/main` on `dhw_planner.py`, `optimizer.py`, `tests/features_plan.py`, and `tests/mutation_survivors.json`.
   - Carry: R12-BATCH-I2-R6

## Preserved / verified items

- **R12-SIMPLIFY-P10 (`tariff.py`)**: `PeakTracker.today_peak` returns `(when.toordinal(), float(best))` (0.0 on a day with no peak). `dev/audit/harnesses/r12_simplify_p10_exact_bill.py --day-peak` printed `cases 4000, on a day without a peak 2724, differences 0; planted 8 kW differs in 2154` (`ev/i2-r6_p10_day_peak.txt`).
- **Batch Q-AG r2 (`f9c8686025`)**: `README.md` restores `return_sensor_shared` and `floor_return_implausible`; `COP_HEAT_METERED`, `COP_NO_ELECTRIC`, `COP_SENSOR` moved to HA-free `draw_range.py` (re-exported from `accuracy.py`) and imported by `setup_check.py`; `tests/config_flow_steps.py` updated for `SelectSelector` and `setup_page` routes; `tests/structure_budgets.json` `recorded_at` stamped to `267af13547f9ff708e93c209b5fc5abacd93abd5`.
- **R12-ONE-ENGINE-P3 probe**: `2g_off`, `3g_off`, `2g_on` all match `nzone_flow_set` and `_valve_draw_circuits` at `3c285eac26`.
- **`tests/assistant.py`**: `ALL 217 assistant checks PASSED` (`ev/i2-r6_assistant.txt`), noting the `assistant._same_value` gap above.

## Verbatim check results

```
RESULT i2_r6_structure=PASS (RC=0, module_excess_loc 19619 <= 19619)
RESULT qag_r2_structure=PASS (RC=0, module_excess_loc 19622 <= 19622)
RESULT main_structure=PASS (RC=0, module_excess_loc 19661 <= 19661)
RESULT i2_r6_closure_no_copies=PASS (RC=0)
RESULT qag_r2_closure_no_copies=PASS (RC=0)
RESULT main_closure_no_copies=PASS (RC=0)
RESULT i2_r6_guard_pins_bare=FAIL (RC=1, ModuleNotFoundError: No module named 'homeassistant')
RESULT qag_r2_guard_pins_bare=FAIL (RC=1, ModuleNotFoundError: No module named 'homeassistant')
RESULT main_guard_pins_bare=FAIL (RC=1, ModuleNotFoundError: No module named 'homeassistant')
RESULT i2_r6_guard_pins_hastub=PASS (RC=0, ALL 664 GUARD PIN CHECKS PASSED)
RESULT qag_r2_guard_pins_hastub=PASS (RC=0, ALL 664 GUARD PIN CHECKS PASSED)
RESULT main_guard_pins_hastub=PASS (RC=0, ALL 661 GUARD PIN CHECKS PASSED)
RESULT trial_join_qag_i2=IDENTICAL_TO_i2_r6 (f9c8686025 is an ancestor of 3c285eac26)
RESULT merge_tree_main_i2_r6=CONFLICT (RC=1, 4 files)
RESULT merge_tree_main_qag_r2=CONFLICT (RC=1, 4 files)
RESULT i2_r6_features_model=FAIL (RC=1, AttributeError: entry_config.number_repairs)
RESULT i2_r6_assistant=PASS (RC=0, ALL 217 assistant checks PASSED)
RESULT i2_r6_p10_day_peak=PASS (RC=0, cases 4000, differences 0; planted 8 kW differs in 2154)
```

Full outputs are in `ev/`:
- `ev/i2-r6_structure.txt`, `ev/qag-r2_structure.txt`, `ev/main_structure.txt`
- `ev/i2-r6_closure.txt`, `ev/qag-r2_closure.txt`, `ev/main_closure.txt`
- `ev/i2-r6_guard_pins.txt`, `ev/qag-r2_guard_pins.txt`, `ev/main_guard_pins.txt`
- `ev/i2-r6_guard_pins_hastub.txt`, `ev/qag-r2_guard_pins_hastub.txt`, `ev/main_guard_pins_hastub.txt`
- `ev/i2-r6_features_model.txt`, `ev/i2-r6_assistant.txt`, `ev/i2-r6_repros.txt`, `ev/i2-r6_p10_day_peak.txt`
- `ev/merge_tree_main_i2-r6.txt`, `ev/merge_tree_main_qag-r2.txt`

## Scope and unrun checks

- `tests/entities.py`, `tests/features_surface.py`, and `tests/features_actuation.py` timed out at 120 s on shared CPU; their failing sites were reproduced directly in `ev/i2-r6_repros.txt`.
- Note: `r12_simplify_p08.py`, `r12_simplify_p09.py`, `r12_simplify_p14_ab.py`, `env_drift.py --all`, full CI gate, and full mutation table were not run (targeted repros establish the blocking mismatches; `claimed_drift.txt` has zero diff between `f9c8686025` and `3c285eac26`). Carry: dismissed: blocked before full harness pass.
- Note: `config_flow.py` also kept Q-AG r2 except switching `_same_setting -> same_setting`, leaving I-2 r5's `DEFAULT_DEVICE_NAME` / `newly_read` edits absent. Carry: R12-SIMPLIFY-P14
