Fix review: blocked 6e1387eb316c1159e4592fe2410ebe06327e1cff structure-budget: 4 structure breaches (dead rounded_hinge, CC/LOC), features_freeze seam refusal, 12 merge conflicts, and test gaps

Round 1 adversarial review of `R12-ONE-ENGINE-CPU` (`origin/handoff/r12-one-engine-cpu` at `6e1387eb316c1159e4592fe2410ebe06327e1cff`, body `origin/handoff-body/r12-one-engine-cpu` at `c5747a8fc604a39c9316d267de850b28f4f8d6b1`, stacked on `97df6db202d8407eccdf1c917e0003940bc45a38`, merge base `ab7f45c2ad693af71ac60614e56cfc76a5e91581`).

## Summary

The numerical optimizations themselves are bit-exact across all tested non-empty cases, and no version, manifest, release-notes, or budget-raise violation is present. The branch is blocked by local structural, seam-freeze, merge-conflict, and test-coverage failures that were skipped or timed out when the body was written.

## Blocking findings

1. **`tests/structure.py` fails (exit 1, 4 breaches plus 1 unrecorded improvement)**:
   - `dead_top_level_symbols`: `1 > 0` (`custom_components/heatpump_optimizer/batchmath.py:86`, `rounded_hinge` has no remaining live caller in `custom_components/`).
   - `functions_cc_over_15`: `26 > 24` (`+2`).
   - `functions_cc_over_25`: `7 > 6` (`+1`; `custom_components/heatpump_optimizer/zone_physics.py:363`, `simulate_nzone`, `cc=40`).
   - `module_excess_loc`: `19981 > 19947` (`+34`).
   - Unrecorded improvement: `class_excess_loc` `15511` vs budget `15515` (`-4`).
2. **`dev/audit/harnesses/features_freeze.py --check` fails (exit 1)**:
   - `tests/features_surface.py` holds span `R12-ONE-ENGINE-CPU: cache-blocked comfort, cached flow balance, span scatter, and end-only slabs match bit for bit`, whose home is `tests/features_model.py`.
3. **`git merge-tree --write-tree origin/main HEAD` conflicts (exit 1, 12 files)**:
   - `custom_components/heatpump_optimizer/comfort_floor.py`
   - `custom_components/heatpump_optimizer/coordinator.py`
   - `custom_components/heatpump_optimizer/dhw_charges.py`
   - `custom_components/heatpump_optimizer/early_cutoff.py`
   - `custom_components/heatpump_optimizer/optimizer.py`
   - `custom_components/heatpump_optimizer/slot_drivers.py`
   - `tests/features_cycle.py`
   - `tests/features_dhw.py` (omitted from the body conflict list)
   - `tests/features_frozen_budgets.json`
   - `tests/features_model.py`
   - `tests/features_plan.py`
   - `tests/features_surface.py`
   - Merge drivers auto-resolved `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`, and `tests/closures.json`.
4. **Mutation coverage gaps in the committed `R12-ONE-ENGINE-CPU` section of `tests/features_surface.py`**:
   - Changing `track_flows = range(6) if full_tracks else ((2,) if lift is not None else ())` to `track_flows = range(6) if full_tracks else ()` in `zone_physics.py` survived `R12-ONE-ENGINE-CPU` (`_nz_weather(16)` carries no `second_source`); killed only by an added `SecondSource` probe.
   - Changing `if not np.all(b <= -half):` to `if not np.all(b <= 0.0):` in `zone_solver.py:comfort_terms` survived `R12-ONE-ENGINE-CPU`; killed only by an added parabola-interior probe (`low - air = -0.01` at `width=0.1`).
   - Dropping `ua` from the `_flow_balance` cache key in `valve_store.py` survived `R12-ONE-ENGINE-CPU` (only one `valve_ua` is exercised there).
   - Skipping the last zone in `zone_groups.py:_weighted_sum_last` survived `R12-ONE-ENGINE-CPU` self-comparison (`full_tracks=True` and `False` both call `_weighted_sum_last`).

## Verified clean

- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: zero diff vs merge base.
- `tests/structure_budgets.json`: zero raises vs merge base (all 6 changed entries decreased).
- `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 (0 refused).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0 (0 refused, 0 stale allow entries).
- `python3 -I tools/audit/seat/ref_privacy.py body-lines`: exit 0 on `BODY.md` and on the full diff `97df6db202d..HEAD`.
- Bit-exact parity checks passed across:
  - `comfort_terms` vs full-array reference across shapes `(n,)` and `(4, n)`, widths `0.0`, `0.1`, `0.15`, `-0.05`, `NaN`, `1e-300`, chunk boundaries (`B=128, 129, 260` at `n=96`, `n=129, 136`), `-0.0`, `NaN`, and empty shapes `B=0` / `n=0`.
  - `_flow_balance` cache consistency across C-order, Fortran-order, and non-contiguous strided arrays of equal values, plus sensitivity to loss, `room_heat_kw`, and `valve_targets` changes; `weights` is read-only.
  - `nzone_valve_delivery` with `ZoneCircuits.any_bypass` both `True` and `False`, single-tank and two-tank wood configurations, and `_stores_backing` across zero, partial, and full draws.
  - `simulate_nzone` with `apart=None` vs `apart=parted` vs single-row vs `full_tracks=False` across unvalved, valved, no-bypass, `SecondSource`, and two-tank setups with duplicates, non-monotonic divergence, `-0.0`, and `NaN`.
  - `_weighted_sum_last` vs `sum_groups` across 1D/2D/3D shapes and `K=1, 4`.
  - `_sides_apart` with `dhw_alone=False` and `dhw_alone=True` on both two-zone and zone-group models.
  - No remaining references to `step_air_slab` in `custom_components/`, `tests/`, or `dev/`.
- Mutants killed by `R12-ONE-ENGINE-CPU` assertions (restored clean after each run):
  - `rounded_hinge_into` clobbering `over` when aliased to `scratch` (`batchmath.py`): killed.
  - `_flow_balance` ignoring loss values (`valve_store.py`): killed.
  - `full_tracks=False` taking `last_after[0, ...]` instead of `last_after[-1, ...]` (`zone_physics.py`): killed.
  - `parted` off-by-one `argmax(axis=1) + 1` (`zone_physics.py`): killed.
  - `nzone_valve_delivery` ignoring `circuits.any_bypass` (`valve_store.py`): killed by bypass delivery assertion (also covered at `tests/features_surface.py:10558`).
  - `parted` comparing step 0 only (`plans[1:, :1] != plans[:-1, :1]`): equivalent mutant on output (forces wider walks without changing values).

## Non-blocking notes

- `Note: body-check: prepr.sh --body-check returned exit 1 with REFUSE carry: UNROUTED body item 8fe5aa95 (## Red checks) against origin/handoff/audit-r11-roster 15aa12f44c4; pr-body, preflight, figures, figure blocks, and ref_privacy passed.`
- `Note: body-accuracy: the body lists 11 conflicting files and omits tests/features_dhw.py; it also claims SecondSource is tested with full_tracks=False, which is absent from the committed R12-ONE-ENGINE-CPU section of tests/features_surface.py.`
- `Note: cache-hygiene: valve_store.py:_flow_balance returns mutable list[float] entries for loss_sums and series_sums; mutating a returned list poisons cached nzone_flow_set output (no current caller mutates them; returning tuple would prevent this).`
- `Note: empty-shape: parted() raises ValueError on n=0 (B=1, B=3) and IndexError on B=0, n=8 (previously B=0, n=8 succeeded with apart=None); only degenerate empty horizons are affected.`
- `Note: ledger: tests/mutation_ledger/killed_by/zone_groups.py/house_temperatures.CMP_BOUND.68bc7ceb.json and house_temperatures.CLAMP_DROP.a25424c9.json still reference replaced sum_groups(...) lines (already noted in the body).`
- `Note: deferred-to-ci: full prepr.sh, tests/entities.py, full tests/features_surface.py, tests/features_model.py, tests/env_drift.py, mypy, archscore, mutation sweeps, and paired full-solve CPU timing remain for CI or an unloaded runner.`
