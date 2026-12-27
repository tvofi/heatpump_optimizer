Fix review: merge d562df30d071ca9a1040e3032d3d7ea7aa4046e8

Delta reviewed: `01808f99c11c70da77e351c45655c6682aff1b68..d562df30d071ca9a1040e3032d3d7ea7aa4046e8` on `handoff/r12-one-engine-p3` (stacked on `97df6db202d8407eccdf1c917e0003940bc45a38`; `origin/main` at `df1b732a1bc45d6b2878ac481414872bb517ddec`). Both round 1 blockers from `probe/pre-one-engine-p3-01808f99-local` (`d653bfd795cdbd732006058ee4dec56a1720b2be`) are resolved cleanly with zero budget raises.

## Round 1 blocker verification

1. **Bypassing zone-group routing (`custom_components/heatpump_optimizer/thermal_model.py:3165`):**
   - `and not zone_bypasses_valve(p)` is removed from `ThermalModel.flow_target_for_indoor`, so valid bypassing `CONF_ZONE_GROUPS` configurations remain on `nzone_flow_set`, matching `valve_store._valve_draw_circuits` (`valve_store.py:404`) and `valve_store.nzone_flow_set` (`valve_store.py:1278`).
   - The stale mutation ledger entry `tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.GUARD_OFF.809200dc.json`, whose recorded `old` line carried the removed guard, is deleted.
2. **Structure excess budget (`custom_components/heatpump_optimizer/thermal_model.py:3162-3163`):**
   - The docstring of `ThermalModel.flow_target_for_indoor` is trimmed back to two lines, restoring both `class_excess_loc` (`15515 <= 15515`) and `module_excess_loc` (`19947 <= 19947`) without changing `tests/structure_budgets.json`.

## Checks run

- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_direct_slab_curve.py parity`: exit 0 (`parity: rows=59 nzone=3 legacy=56 mismatches=0`).
- Targeted `tests/features_model.py:12052-12078` (bypassing `CONF_ZONE_GROUPS` check for `2g_off`, `3g_off`, `2g_on`): exit 0 (`ALL 1 TARGETED FEATURES_MODEL PASSED`); file parses via `ast.parse` and all referenced names are defined before line 12052.
- Targeted `tests/features_surface.py:10795-10808` (three-group bypassing flow target assertion): exit 0 (`ALL 2 TARGETED FEATURES_SURFACE PASSED`); file parses via `ast.parse` and all referenced names are defined before line 10803.
- Mutant check restoring `and not zone_bypasses_valve(p)` on `thermal_model.py:3165` (restored immediately after run; `git status --short` clean):
  - `dev/audit/harnesses/r12_direct_slab_curve.py parity`: exit 1 (`parity: rows=59 nzone=3 legacy=56 mismatches=36`; first mismatch `4.345522` on `nzone bypass 2g (two_zone off)` at `-15.0` outdoor for `23.0` target and circuit).
  - Targeted `tests/features_model.py:12052-12078`: exit 1 (`1 of 1 TARGETED FEATURES_MODEL FAILED`; deltas `2g_off: 4.345522`, `3g_off: 5.169375`, `2g_on: -0.595391`).
  - Targeted `tests/features_surface.py:10795-10808`: exit 1 (`1 of 2 TARGETED FEATURES_SURFACE FAILED`).
- `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`, `class_excess_loc 15515 <= 15515`, `module_excess_loc 19947 <= 19947`).
- `python3 tools/audit/seat/ref_privacy.py --check`: exit 0 (`37 file(s) with a push site, 14 guarded, 7043 line(s) added since ab7f45c2ad69 judged, 0 refused`).
- `python3 tools/audit/seat/tmp_paths.py --check`: exit 0 (`0 refused, 0 stale allow entries at HEAD, ledger lines added since ab7f45c2ad69`).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/structure_budgets.json`: unchanged across `01808f99c11c..d562df30d071` and `97df6db202d8..d562df30d071`.

## Non-blocking notes

- `node tools/policy/policy_lint.mjs` reported `TOTAL: 0 error(s) across 58 policy file(s)` and exited 1 solely on `FIXTURE VACUOUS: attribution ReDoS guard failed (ETIMEDOUT)` under host load; this delta touches no policy files.
- `git merge-tree --write-tree origin/main HEAD` exited 1 with the same 12 content conflicts carried from round 1 (`comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `optimizer.py`, `slot_drivers.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`).
- `dev/audit/harnesses/r12_direct_slab_curve.py:141` takes `[idx for idx, g in enumerate(p.zone_groups) if not g.bypasses_valve][0]`, which succeeds for the three `nzone_rows` fixtures but assumes at least one non-bypassing group.
- Full `tests/features_model.py`, `tests/features_surface.py`, and CI suite runs were not executed locally (owned by GitHub Actions CI).
