Fix review: merge 04d74dd1c19d9446f518035935db04bb28dc2f48

Round 1, full adversarial review of `04d74dd1c19d9446f518035935db04bb28dc2f48` against base `5611498b4ebc778f4cd4d701c5237d5a0f93e474` (body ref `7b89447ee54fe1b5ea3aee260f3b5720f620e5fd`). No blockers found.

## Blocking findings

none

## Notes (non-blocking)

1. Note: full `tests/features_plan.py` was not re-run in this review (skipped to avoid the 90 m run on a shared worker). The added `freq_control` section (5 checks) and the existing `freq_control` block (lines 10355-10375, 2 checks) were extracted verbatim and executed in an isolated copy of `custom_components/` with `tests/hastub`: unmutated null control passed 5/5 and 2/2, and mutated-copy probes killed 7/7 `freq_control.py` anchors (4 new, 3 existing). Base drift between `df1b732a1bc4` (cited in `BODY.md` for its full 503-check plan-seam run) and `5611498b4ebc` was verified to touch only 8 unrelated nightly ledger rows and `tests/mutation_survivors.json` (0 Python files changed).
   Carry: dismissed: targeted slices verified and base drift confirmed inert

2. Note: `tests/mutation_table.py` inventory reports 2 unpinned `freq_control.py:FrequencyMap.observe CMP_BOUND 9ffc3787` sites absent from `tests/mutation_survivors.json` at `5611498b4ebc`; `BODY.md` accurately notes these as out of scope for this survivor batch.
   Carry: dismissed: outside `tests/mutation_survivors.json` batch scope

3. Note: `tests/mutation_ledger/survivor_triage/external_heat.py/ExternalHeatDetector.forecast_free_heat.CMP_BOUND.510bef24.json` notes the theoretical IEEE-754 round-trip on `(step_kw * dt_hours) / dt_hours`; a sweep over rates 0.1..19.9, 11 `dt_hours` values (including `1/3`, `1/6`, `1/7`, `0.1`, `0.3`), and horizons 1..12 produced 0 `rem > 0` hits.
   Carry: dismissed: rounding-noise caveat accurately stated

## What holds

- Scope and conflicts: `git diff 5611498b4ebc778f4cd4d701c5237d5a0f93e474...04d74dd1c19d9446f518035935db04bb28dc2f48 --name-status` lists 66 files: `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/mutation_survivors.json`, 48 new `tests/mutation_ledger/killed_by/` JSON rows, and 14 new `tests/mutation_ledger/survivor_triage/` JSON rows. Zero files touched under `custom_components/`, zero edits to `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, any `*_budgets.json`, or `tests/features.py`. `git merge-tree --write-tree origin/main 04d74dd1c19d9446f518035935db04bb28dc2f48` exits 0 (`5b290dacb0f1b35cdd4b09db9798558a28f1cbfa`). `dev/governance/roles/` has zero diff against `origin/main`.
- Exact 62-site accounting: `tests/mutation_survivors.json` moves 218 -> 156 entries (`-62`, `+0`), with 0 remaining entries in `external_heat.py`, `thermal_model.py`, or `freq_control.py`. The 62 removed keys match the disjoint union of 48 `killed_by` anchors (17 `external_heat.py`, 11 `thermal_model.py`, 20 `freq_control.py`) and 14 `survivor_triage` anchors (4 `external_heat.py`, 10 `thermal_model.py`), and all 62 recorded `old` lines appear in production source.
- Adversarial audit of all 14 `equivalent` entries:
  - `external_heat.py` (4): `forecast_free_heat` `CLAMP_DROP 5a8220c3` (`range(horizon_steps)` ensures `horizon_steps >= 1`), `CMP_BOUND 0f2b21e6` and `GUARD_OFF 0f2b21e6` (early-exit `break`; subsequent iterations clamp `max(0.0, budget / dt_hours) = 0.0` into pre-zeroed `out`), and `CMP_BOUND 510bef24` (`step_kwh == budget` round-trip noted above).
  - `thermal_model.py` (10): `compute_solar_gain CMP_BOUND eae534b7`, `flow_lift_factor CMP_BOUND efbff1f2` (verified against `cop_law.carnot_ratio`), `clamp CMP_BOUND 04d3d99a` and `55e7d0fb` (no-op at floor), `seasonal_inlet_temp CMP_BOUND 855229b8`, `topology_layout GUARD_OFF 0486e863` (verified `nzone_active`, `several_zones`, `valve_store.zone_bypasses_valve`, `mixing_valve.is_throttling`, and `const.topology_layout_valid` depend solely on fields in `key`), `wood_tank_heat_loss_coefficient GUARD_OFF 0486e863` (verified `const.default_buffer_cooling_rate` -> `buffer_tank_surface_area` and `wood_tank_thermal_mass` depend solely on `wood_tank_volume`), `dhw_coil_draw_reduction CLAMP_DROP 774fbd01` (`max(0.0, dhw_setpoint - t_in)` downstream) and `CMP_BOUND 356d41c6` (`0.0 * ... = 0.0`), and `mold_safe_room_floor CLAMP_DROP 0a63a064` (negative RH yields `e <= 0.0 <= 1e-9` returning `-100.0`; Python `max(nan, 0.0)` preserves `nan`).
- Independent mutated-copy probes (15/15 killed, isolated temp copy of `custom_components/` with `tests/hastub`):
  - Null control (unmutated): `external_heat` 7/7, `thermal_model` 6/6, `freq_control_new` 5/5, `freq_control_existing` 2/2 passed.
  - Killed `external_heat.py` (4/4): `_activate.GUARD_OFF.2e99ab69`, `_rate.CMP_BOUND.eadff52f`, `_update_displacement.CMP_BOUND.82516875`, `forecast_free_heat.CLAMP_DROP.898d8372`.
  - Killed `thermal_model.py` (4/4): `ThermalModel.dhw_coast_hours.CMP_BOUND.fd0497c0`, `dew_point_for_pressure.CLAMP_DROP.1aaf97b9`, `dhw_coil_draw_reduction.CLAMP_DROP.6cd2cb5a`, `learner_newton_step.CMP_BOUND.e46c5e3e`.
  - Killed `freq_control.py` new section (4/4): `@module.CONST.a7f8a383`, `FrequencyMap.observe.CLAMP_DROP.7f627201`, `FrequencyMap.from_dict.CMP_BOUND.06fe69d6`, `FrequencyWatchdog.note_report.CMP_BOUND.64373850`.
  - Killed `freq_control.py` existing lines 10355-10375 (3/3): `@module.CONST.5157d913`, `FrequencyMap.observe.CMP_BOUND.5122248d`, `FrequencyMap.observe.GUARD_OFF.5122248d`.
- Checks run at `04d74dd1c19d9446f518035935db04bb28dc2f48`:
  - `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (rc=0)
  - `tools/audit/seat/ref_privacy.py --check`: 38 files with push site, 14 guarded, 469 added lines judged, 0 refused (rc=0)
  - `tools/audit/seat/tmp_paths.py --check`: 0 refused, 0 stale allow entries (rc=0)
  - `tests/mutation_table.py --routing`: `156 open, 146 routed, 10 unrouted (0 past 3 d), 61 gap, 0 gap unowned, 0 gap past due` (rc=0; 0 unrouted in the 3 modules)
  - `mutation_table` validators: `ledger_form_problems: []`, `layout_problems: []`, `triage_problems: []`
  - `tests/mutation_table.py --scope changed --base 5611498b4ebc778f4cd4d701c5237d5a0f93e474`: `184 unpinned site(s) of 11746 candidate sites, 254 at the ratchet base 5611498b4ebc778f4cd4d701c5237d5a0f93e474; the ledger agrees with the deterministic inventory`; `MUTATION TABLE PASSED (empty scope)` (rc=0)
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED` (rc=0)
  - `tests/features_inputs.py`: `ALL 387 FEATURE CHECKS (inputs) PASSED` (rc=0)
  - `tests/features_model.py`: `ALL 746 FEATURE CHECKS (MODEL SEAM) PASSED` (rc=0)
