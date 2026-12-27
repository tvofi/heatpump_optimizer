Fix review: merge 9b6a5a2343147a6d172022d02abacdf71f653387

Round 2 adversarial delta review of `R12-ONE-ENGINE-CPU` (`origin/handoff/r12-one-engine-cpu` at `9b6a5a2343147a6d172022d02abacdf71f653387`, delta `6e1387eb316c..9b6a5a234314`, body `origin/handoff-body/r12-one-engine-cpu` at `189b76606d0d2a3fe7c2ddea7bebea49fb36f7f3`, stacked on `R12-ONE-ENGINE-P2` commit `97df6db202d8407eccdf1c917e0003940bc45a38`, merge base `ab7f45c2ad693af71ac60614e56cfc76a5e91581`).

## Summary

All Round 1 code, structure, freeze-seam, and test-coverage blockers are resolved in `6e1387eb316c..9b6a5a234314`. The branch passes `tests/structure.py` with zero raises and two recorded reductions, passes `dev/audit/harnesses/features_freeze.py --check`, passes policy, privacy, tmp-path, and body checks, and kills all targeted mutants across the Round 2 delta and prior mutation gaps.

## Round 1 blocker verification

1. **Dead top-level symbol resolved**: `batchmath.rounded_hinge_into` is unified into `rounded_hinge(over, width, out=None, scratch=None)` (`custom_components/heatpump_optimizer/batchmath.py:71`). Existing callers and aliased `out`/`scratch` calls behave identically; `dead_top_level_symbols=0`.
2. **Complexity and module/class excess LOC resolved**: `zone_physics.simulate_nzone` is factored into `_horizon_spans`, `_run_span`, `_scatter_values`, `_scatter_span`, `_scatter_end_slabs`, and `_assemble_nzone_run` (`functions_cc_over_25=6`, `functions_cc_over_15=24`). `dhw_clock_hours`, `end_state`, and `uncoupled_dhw_tracks` moved from `thermal_model.py` to `zone_physics.py` (with `optimizer.py` importing `end_state` from `zone_physics`, and `zone_physics.py` still performing no runtime import of `thermal_model`). `step_humidity` replacement (`None if humidity is None else float(humidity[i])`) matches `thermal_model.py:2765` verbatim. `tests/structure_budgets.json` lowers `class_excess_loc` (`15515 -> 15512`) and `module_excess_loc` (`19947 -> 19946`) with zero raises over either the delta or merge base.
3. **Feature freeze seam resolved**: `dev/audit/harnesses/features_freeze.py --check` exits 0 with `FEATURES FREEZE: HOLDS (0 refusal(s))`.
4. **Mutation coverage and hygiene gaps resolved**:
   - `valve_store._flow_balance` now returns immutable `tuple` entries for `loss_sums` and `series_sums` alongside read-only `weights`.
   - `zone_physics.parted` and `_horizon_spans` guard `B=0` and `n=0`; `zone_groups.zone_loss` guards empty `wind_speeds`.
   - `tests/features_surface.py` `R12-ONE-ENGINE-CPU` passes `10/10` standalone checks covering `SecondSource` with `full_tracks=False`, parabola-interior comfort bounds, isolated `NaN` propagation, `_flow_balance` `ua` key and immutability, `_weighted_sum_last` and `house_temperatures` across 1D/2D/3D shapes, and empty batch/horizon shapes.

## Verification results

- `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`; `dead_top_level_symbols=0`, `functions_cc_over_15=24`, `functions_cc_over_25=6`, `class_excess_loc=15512`, `module_excess_loc=19946`, zero raises).
- `python3 dev/audit/harnesses/features_freeze.py --check`: exit 0 (`FEATURES FREEZE: HOLDS (0 refusal(s))`).
- `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 (0 refused).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0 (0 refused, 0 stale allow entries).
- `python3 -I tools/audit/seat/ref_privacy.py body-lines` on `BODY.md` and `6e1387eb316c..9b6a5a234314`: exit 0.
- `bash tools/pr/prepr.sh --body-check BODY.md`: exit 0 (`pr-body ok`, `carry ok`, `preflight ok`, `figures ok`, `figure blocks ok`, `ref_privacy ok`, `ref_privacy (body) ok`).
- Version and budget files: zero diff on `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` against both merge base `ab7f45c2ad69` and P2 base `97df6db202d8`; zero raises in `tests/structure_budgets.json`.
- Standalone `R12-ONE-ENGINE-CPU` section of `tests/features_surface.py`: `checks=10 failures=0`.
- Extra edge-case probes passed: `rounded_hinge` with integer input, `out`-only, `NaN` width, and negative width; `parted` and `simulate_nzone` across `(0, 0)`, `(0, 8)`, `(1, 0)`, and `(3, 0)` with wood tank, `apart=None`/`parted`, and `full_tracks=True`/`False`; `zone_loss` on empty weather; `dhw_clock_hours`, `end_state`, and `uncoupled_dhw_tracks` (coupled returning `None`, coil returning `None`, uncoupled with `WalkTrail`, and `dhw_alone=True` with `humidity=None`).

## Mutant checks (isolated in-memory probes)

- `batchmath.py:rounded_hinge` alias clobber (`subtract` into `work` before `add`): KILLED (`failures=1`).
- `batchmath.py:rounded_hinge` missing `2.0 *` divisor (when only `batchmath` is patched): KILLED (`failures=2`); when both `batchmath` and `zone_solver` see the mutated function, `tests/features_surface.py` self-compares and survives, while `tests/features_model.py:11937` (`abs(_tkc_h[1000] - 0.0125) < 1e-12`) KILLED it.
- `zone_physics.py:parted` dropping empty-shape guards: KILLED (`ValueError`).
- `valve_store.py:_flow_balance` returning mutable `list` entries: KILLED (`failures=1`).
- `valve_store.py:_flow_balance` cache ignoring `ua`: KILLED (`failures=1`).
- `zone_physics.py:simulate_nzone` dropping source book from `track_flows` when `full_tracks=False`: KILLED (`failures=1`).
- `zone_physics.py:_scatter_end_slabs` reading `last_after[0, ...]` instead of `last_after[-1, ...]`: KILLED (`failures=1`).
- `zone_groups.py:zone_loss` dropping empty `wind_speeds` guard: KILLED (`IndexError`).
- `zone_groups.py:_weighted_sum_last` skipping the last zone: KILLED (`failures=1`).
- `zone_solver.py:comfort_terms` under-floor skip `b <= 0.0`: KILLED (`failures=1`).
- `zone_solver.py:comfort_terms` over-ceiling skip `b <= 0.0`: KILLED (`failures=1`).
- `zone_solver.py:comfort_terms` both guards `np.any(b > -half)` (swallowing `NaN`): KILLED (`failures=1`).

## Notes

- Note: merge-tree: `git merge-tree --write-tree origin/main HEAD` exits 1 with 12 conflicts (`comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `optimizer.py`, `slot_drivers.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`), with `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt`. Comparing against `git merge-tree --write-tree origin/main 97df6db202d8407eccdf1c917e0003940bc45a38` shows the exact same 12 conflicts are inherited from the unmerged P1/P2 stack, with zero new conflicts added by `R12-ONE-ENGINE-CPU`. Rebase onto `origin/main` is owed when the stack lands.
- Note: mutation-self-compare: inside `tests/features_surface.py`'s `R12-ONE-ENGINE-CPU` section, `rounded_hinge` is compared against itself, so omitting `2.0 *` from the divisor survives that section if both `batchmath` and `zone_solver` load the mutated function; `tests/features_model.py:11937` pins the analytical midpoint `w/8 = 0.0125` and kills it.
- Note: deferred-to-ci: full `prepr.sh`, `tests/entities.py`, full `tests/features_surface.py` and `tests/features_model.py`, `tests/env_drift.py`, `mypy`, `tools/audit/archscore/score.py --delta`, mutation ledger refresh for the two `house_temperatures` entries, full mutation sweeps, and paired full-solve CPU timing after `full_tracks=False` remain for CI or an unloaded runner.
