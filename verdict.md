Fix review: blocked 58b322feeedad01367a2644984560484c45f4f52 physics-defect: _series_step_tank drops non-monotonically at tank_c=lift_c (-4.19 K) and jumps at alpha=1 (+3.51 K), ignores pump/loss (+3.07 K) and source cap (sign flip); 3 content conflicts vs origin/main
bus-nonce: a8db3f07

Round: r6 (PR #4967, head 58b322feeedad01367a2644984560484c45f4f52, origin/main b1664ef07e3fa44f15db86339a46a1a063e71bfd, merge-base 1f2437be8c6fadcbe04a2b684760433fdc3d89f7).
Per dev/governance/roles/fix-review.md, round 4 onward owes a re-cut.

## Blocking findings

1. **Non-monotonic drop at `tank_c = lift_c` (`custom_components/heatpump_optimizer/valve_store.py:738`)**:
   - `(tank_c < lift_c) & (alpha > 1.0)` stops step-averaging at `tank_c >= lift_c`, switching from exponential step-averaging to unaveraged `share = 1.0`.
   - Test parameters (`tests/features_model.py`, `fl=40.484375`, `alpha=2.0690`): raising `tank_c` from `40.48` to `40.49` drops `out0` from `37.385` to `33.198` (`-4.187 K`) and `outp` from `42.558` to `38.371` (`-4.187 K`). Two-zone `out2` drops from `37.384` to `33.198` (`40.47 -> 40.49`). The test stops `_hy_stiff_tanks` at `36.0`, below `flow_set`.
   - Curated fixture `stv_store_combi_hybrid` (`fl=36.7589`, `alpha=2.2772`): raising `tank_c` from `36.75` to `36.77` drops `out0` from `34.464` to `30.990` (`-3.474 K`) and `outp` from `39.344` to `35.870` (`-3.474 K`).
   - Reaches `single_valve_rates`, `two_zone_lift`, and `nzone_valve_delivery` via `_step_series_lift`.

2. **Jump discontinuity at `alpha = 1.0` (`custom_components/heatpump_optimizer/valve_store.py:736-738`)**:
   - Switches abruptly from `phi2 = 0` (`alpha <= 1.0`) to `phi2(1) = exp(-1) = 0.3679` (`alpha > 1.0`).
   - With `hold_temp_c=50.0`: `fl=42.00` (`alpha=0.9655`) gives `tout=35.345` vs `fl=42.50` (`alpha=1.0110`) giving `tout=38.851` (`+3.506 K`).
   - Without `hold_temp_c`: buffer volume `1035.0 L` (`alpha=0.9995`) gives `tout=36.953` vs `1034.0 L` (`alpha=1.0005`) giving `tout=37.696` (`+0.743 K` for `1 L`).

3. **Ignores `thermal_power` and `q_buf_loss` (`custom_components/heatpump_optimizer/valve_store.py:725-738`)**:
   - `_series_step_tank` integrates the zero-pump, zero-loss decay instead of including `thermal_power - q_buf_loss`.
   - Compared with 1000-substep `series_lift` at `thermal_power=12.0 kW`:
     - Test params (`alpha=2.0690`): `err=+2.408 K` (`tc=30.0`), `+3.071 K` (`tc=32.0`), `+2.975 K` (`tc=35.0`), `+2.969 K` (`tc=40.47`), `-1.220 K` (`tc=40.49`).
     - `stv_store_combi_hybrid` (`alpha=2.2772`): `err=+2.942 K` (`tc=35.0`), `+2.940 K` (`tc=36.75`), `-0.535 K` (`tc=36.77`).

4. **Ignores `source.capacity_kw` clipping (`custom_components/heatpump_optimizer/valve_store.py:725-738`)**:
   - Asymmetric two-zone case (`z_rad=20.0`, `z_floor=35.0`, `fl=45.0`, `tc=35.0`, `source.capacity_kw=1.0`): 1000-substep reference yields `st=-1.000 kW` (`tout=35.431`); head flips sign to `st=+1.277 kW` (`tout=34.449`, `2.277 kW` / `-0.982 K` error).

5. **Merge conflicts against `origin/main` (b1664ef07e3fa44f15db86339a46a1a063e71bfd) (`ev/merge_tree.txt`)**:
   - `git merge-tree --write-tree origin/main HEAD` exits `1` with 3 content conflicts outside claim files:
     - `custom_components/heatpump_optimizer/dhw_planner.py`
     - `custom_components/heatpump_optimizer/optimizer.py`
     - `tests/features_plan.py`
   - `tests/closures.json` auto-resolved via `LEDGER-MERGE`.

6. **CLI flag shadowing (`tests/setup_outcomes.py:3563-3593, 3638-3643`)**:
   - Passing `--curated-only --probe-combi` returns at line 3593 before `if args.probe_combi:` at line 3638, silently skipping `--probe-combi`.

## Independent checks

RESULT tests/structure.py: rc=0 STRUCTURE RATCHET PASSED (module_excess_loc 19636 <= 19636, in_function_copies 0 <= 0)
RESULT tests/guard_pins.py: rc=0 ALL 664 GUARD PIN CHECKS PASSED
RESULT tests/physics_metamorphic.py: rc=0 ALL 38 PHYSICS METAMORPHIC ORACLES PASSED (5.94s)
RESULT tests/features_model.py: ALL 738 FEATURE CHECKS (MODEL SEAM) PASSED (printed before outer command timeout)
RESULT tests/comment_ratchet.py: rc=0 long_units_base=1911 long_units_head=1896
RESULT tests/env_drift.py --claims-only origin/main: rc=0 claims hygiene: origin/main ok
RESULT tests/closure.py no-copies: rc=0 no test file defines a symbol production also defines
RESULT tools/audit/seat/ref_privacy.py --check: rc=0 0 refused
RESULT tools/audit/seat/tmp_paths.py --check: rc=0 0 refused
RESULT setup_outcomes combi direct: 4/4 curated combi fixtures errs=[], combi_4942 ok=true (max_tot=3.0, over_cap=0.0), combi_39_41 ok=true (diff_buf_c=0.1428/0.5613, diff_dhw_c=0.0)
RESULT setup_outcomes --curated-only (full 30): incomplete (stopped at 29:31 elapsed / 23:25 CPU under shared 4-core contention; 31 slab_state log lines, 0 FAIL/RESULT/SUSPECT lines)
RESULT setup_outcomes check_combi_24h_lane (55 rows): not run
RESULT version-files-untouched: VERSION, custom_components/heatpump_optimizer/manifest.json, RELEASE_NOTES.md have 0 diff vs merge-base
RESULT roles-current: empty diff on dev/governance/roles/ between merge-base and origin/main
RESULT budgets: structure_budgets.json, coverage_budgets.json, features_frozen_budgets.json moved down only
RESULT mutation-proof: M1 (disable _series_step_tank) and M2 (CLAMP_DROP flow_c-z) flip r6 test arm True->False; M3 (phi2 for all alpha>0) stays True
RESULT parity-and-null: two_zone_lift scalar-vs-batch max_diff=0.0; single_valve_rates tank_bal=0.00e+00; r11_outside_hybrid_source null_scalar=0.0e+00 null_batch=0.0e+00

## Notes

Note: round-limit: round 6 (r6); r5 merged origin/handoff/r12-d2-combi-r8 (e6f04ac71d) into #4967, growing the diff vs merge-base to 247 commits and 88 non-ledger files (+13725/-2298).
Note: line-rewrap-ratchet: r6 collapsed 5 existing expressions in valve_store.py onto single lines to stay at module_excess_loc 19636 <= 19636, adding two_zone_uas.RETURN_DEL.334da00b and valve_ua.RETURN_DEL.1cd34094 to tests/mutation_ledger/killed_by/.
Note: carry-audit-absent: tools/policy/carry_audit.py is not present in HEAD.
