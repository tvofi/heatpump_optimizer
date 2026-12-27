Fix review: blocked 01808f99c11c70da77e351c45655c6682aff1b68 class-open: zone-group bypass falls into single-zone or legacy two-zone valve_flow_set

Round 1 adversarial review of `origin/handoff/r12-one-engine-p3` at `01808f99c11c70da77e351c45655c6682aff1b68` (stacked on `97df6db202d8407eccdf1c917e0003940bc45a38`; merge base with `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d` is `ab7f45c2ad693af71ac60614e56cfc76a5e91581`).

## Blocking findings

1. **`custom_components/heatpump_optimizer/thermal_model.py:3166-3171` (`class-open`):**
   Removing `and not p.slab_fed_direct` from line 3168 while leaving `and not zone_bypasses_valve(p)` on line 3166 breaks `ThermalModel.flow_target_for_indoor` for valid `CONF_ZONE_GROUPS` configurations where any group sets `bypasses_valve=True` (`nzone_active=True`, `slab_fed_direct=True`, `topology_layout="valve_upper_direct_slab"`).
   - Previously, both guards failed and execution fell through to the unvalved `mixing_valve.flow_setpoint` on `house_heat_loss_base`.
   - At head, execution enters line 3168 and calls `valve_flow_set` instead of `nzone_flow_set`: with `two_zone_enabled=False` (default) it takes the single-zone branch; with `two_zone_enabled=True` it takes the legacy two-zone branch.
   - Meanwhile `_valve_draw_circuits` (`valve_store.py:404`) and `nzone_flow_set` (`valve_store.py:1278`) already apply the zone-law curve even when a group bypasses the valve. Callers `smart_write` (`coordinator.py:6871`), `sysid._valve_regulates` (`sysid.py:334`), and `flow_lift.curve_supply_temp` (`flow_lift.py:124`) now diverge sharply from the plant curve.
   - Reproduction (valid `CONF_ZONE_GROUPS` passing `entry_config._read_zone_groups` with empty error, `mixing_valve_mode="smart_write"`, `buffer_tank_volume=500.0`, `internal_gains=0.5`, outdoor `-15.0 C`, target `23.0 C`):
     - 2 groups (`slab` 0.5/0.08/0.6 bypassing + `direct` 0.5/0.08/0.4), `two_zone_enabled=False`: `nzone_flow_set` / `_valve_draw_circuits` = `29.167901 C`, parent `flow_target_for_indoor` = `27.885714 C` (`-1.28 K`), head `flow_target_for_indoor` = `34.378571 C` (`+5.21 K`).
     - 3 groups (adding a third `direct` group 0.3/0.04/0.2), `two_zone_enabled=False`: `nzone_flow_set` = `28.670815 C`, head `flow_target_for_indoor` = `34.378571 C` (`+5.71 K`).
     - 2 groups with `two_zone_mode="on"`: `nzone_flow_set` = `29.167901 C`, head `flow_target_for_indoor` = `29.437658 C` (`+0.27 K`).
   - Neither `tests/features_model.py:12036-12051` nor `dev/audit/harnesses/r12_direct_slab_curve.py:52` covers `nzone_active=True` (0 of 56 harness rows). Dropping `and not zone_bypasses_valve(p)` from line 3166 aligns `flow_target_for_indoor` with `_valve_draw_circuits` and `nzone_flow_set`.

2. **`custom_components/heatpump_optimizer/thermal_model.py:3162-3164` (`structure-budget`):**
   `tests/structure.py` exits 1 with two breached budgets directly introduced by wrapping the docstring of `ThermalModel.flow_target_for_indoor` from 2 lines to 3 lines (`ThermalModel` is 1,529 LOC > 300; `thermal_model.py` is 4,416 LOC > `MODULE_LOC_LIMIT=2000`; `valve_store.py` is 1,395 LOC < 2000 so its net -2 lines yield zero module excess reduction):
   - `FAIL class_excess_loc 15516 > 15515 (+1)`
   - `FAIL module_excess_loc 19948 > 19947 (+1)`
   Shortening that docstring back to 2 lines (removing the obsolete zone-group bypass exception once line 3166 is fixed) restores both counts without touching `tests/structure_budgets.json`.

## Checks run

- `tests/structure.py`: exit 1 (`FAIL class_excess_loc 15516 > 15515 (+1)`, `FAIL module_excess_loc 19948 > 19947 (+1)`).
- `dev/audit/harnesses/features_freeze.py --check`: exit 1 (`FEATURES FREEZE: REFUSED (1 refusal(s))`, inherited part 1 span in `tests/features_model.py` whose seam home is `tests/features_surface.py`).
- `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`).
- `tools/audit/seat/ref_privacy.py --check`: exit 0 (`37 file(s) with a push site, 14 guarded, 6943 line(s) added since ab7f45c2ad69 judged, 0 refused`).
- `tools/audit/seat/tmp_paths.py --check`: exit 0 (`0 refused, 0 stale allow entries at HEAD`).
- `git merge-tree --write-tree origin/main HEAD`: exit 1 with 12 content conflicts (`comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `optimizer.py`, `slot_drivers.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`); auto-resolved `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`, and `tests/closures.json`.
- Legacy two-zone direct-slab parity check (`lower_floor_loss_ratio=1.3`, outdoor `-15.0 C`, target `21.0 C`): `valve_flow_set` matches `nzone_flow_set` on `legacy_zone_groups` at equal losses (`28.00560412443818 C` without room heat; `27.28261126288887 C` vs `27.282611262888867 C` with `(0.2, 0.4)` room heat). For default legacy direct slab with no room heat, parent `flow_target_for_indoor` equals the old summed curve (`26.276571428571 C`).
- Policy/metadata diffs over three-dot diff vs `origin/main`: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched; `*_budgets.json` are untouched by `01808f99c11` (all three-dot changes vs `origin/main` are inherited reductions); `tests/golden/claimed_drift.txt` is untouched by `01808f99c11`; `dev/governance/roles/fix-review.md` is unchanged vs `origin/main`.

## Targeted checks and mutation proof

Executed `tests/features.py` (`_tz_unchanged`) and `tests/features_model.py` (`R12-ONE-ENGINE-P3` assertion block) against head and isolated single-change mutants (all restored cleanly afterward):
- Baseline: exit 0 (`features._tz_unchanged=True features_model.P3=True`).
- Mutant 1 (restore `elif p.slab_fed_direct:` summed-loss branch in `valve_store.py`): killed, exit 1 (`False`/`False`).
- Mutant 2 (restore `and not p.slab_fed_direct` on `thermal_model.py:3168`): killed, exit 1 (`False`/`False`).
- Mutant 3 (disable `if room_heat_kw is not None:` in `valve_store.py` two-zone `else:` branch): survived both P3 checks, exit 0 (`True`/`True`), because `features_model.py:12049-12050` compares `direct` and `slab_shunt` to each other; that line remains pinned separately by `tests/features_surface.py:7451` and `valve_flow_set.GUARD_OFF.60333f05~3.json`.
- Mutant 4 (pass `0.0` instead of `u_lower` in `thermal_model.py:3171`): killed, exit 1 (`False`/`False`).

## Notes

- Note: inherited-red: `dev/audit/harnesses/features_freeze.py --check` fails on the part 1 span placed in `tests/features_model.py` instead of `tests/features_surface.py`.
- Note: inherited-conflict: `git merge-tree --write-tree origin/main HEAD` reports 12 content conflicts against `origin/main`, including `tests/features_model.py`.
- Note: golden-drift-pending: `tests/golden/claimed_drift.txt` is untouched pending measured golden drift on `valve_upper_direct_slab`.
- Note: harness-coverage: `dev/audit/harnesses/r12_direct_slab_curve.py` (56 rows) exercises only `two_zone_enabled and slab_fed_direct` and skips `nzone_active` installs with `bypasses_valve=True`.
- Note: mutant-scope: `tests/features_model.py:12049-12050` checks equality between two layouts rather than a room-heat sensitivity assertion (Mutant 3 survived those two checks alone, though `tests/features_surface.py:7451` pins it).
- Note: ci-deferred: full `prepr.sh`, `tests/entities.py`, full `tests/features_model.py` (cancelled after 5m40s in favor of targeted P3 checks), `tests/run.sh`, `tests/stress.py`, `env_drift.py --all`, and mutation sweeps are deferred to GitHub Actions CI.
