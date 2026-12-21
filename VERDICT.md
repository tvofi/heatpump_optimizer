Fix review: blocked b77631ceebb10bcb2868d236038d2ad798e071ff class-open: custom_components/heatpump_optimizer/optimizer.py:6402 (_deferred_energy_cost gates buffer COP re-pricing on p.two_zone_enabled)

Round: 1 (first review of PR #4807; PR body calls head b77631ceebb10bcb2868d236038d2ad798e071ff a Round 2 fixer repair atop 42a50f566f0b2f21b8b3cd84698ba20478ea46ef).
Base: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (origin/main, VERSION 11.0.0).
Head: b77631ceebb10bcb2868d236038d2ad798e071ff (confirmed via git ls-remote origin refs/pull/4807/head).
Role diff (merge-base...origin/main -- dev/governance/roles/): empty.
Merge tree (git merge-tree --write-tree origin/main HEAD): ececa8c00efca57805a11ae3754313ef417b89ac (clean, rc=0).

## Blocking findings

1. `class-open`: `custom_components/heatpump_optimizer/optimizer.py:6402-6405` (`_deferred_energy_cost`).
   - Issue #4660's stated seam rule (`grep -n 'buffer_tank_thermal_mass' custom_components/heatpump_optimizer/optimizer.py`) returns 3 sites:
     - `4073` (`_terminal_cost`, gated on `params.buffer_is_store`, which requires `is_throttling(mode)` and sufficient tank volume).
     - `6403` (`_deferred_energy_cost`, still gated on `if p.two_zone_enabled:`, neither updated in the diff nor dispositioned in the PR body).
     - `6641` (`_stored_thermal_energy`, updated to `mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode)`).
   - `thermal_model.py:1095` sets `cop_flow_carnot = mixing_valve.is_throttling(mixing_valve_mode)`, so single-zone valved installs charge the buffer at flow-derated COP. Moving `_stored_thermal_energy` under `buffer_modelled` without moving `_deferred_energy_cost:6402` adds single-zone valved buffer energy into `stored_gap` at plain space COP instead of buffer marginal COP.
   - Measured (`evidence/deferred-cost-probe.txt`): on `ThermalParameters.from_config` (`two_zone_enabled=False`, `mixing_valve_mode="manual"`, `buffer_tank_volume=200.0`, `cop_flow_carnot=True`), a 12 h winter solve (`out=-2.0 C`, `base_end.buf=37.739`, `opt_end.buf=23.160`, `buf_cap=70.000`, `buf_gap=3.3824 kWh_th`, `refill_price=0.4750`) prices the buffer share at `0.5923 SEK` (`cop_plain=2.7125`, `dc_head=3.6131 SEK`) vs `1.0350 SEK` (`cop_buf=1.5522`, `dc_fixed=4.0558 SEK`) when line 6402 uses `buffer_modelled` (`delta=0.4427 SEK`, `+74.7%` on buffer share, `+12.3%` on total). None of the 50 `tests/golden.py` scenarios sets `two_zone=False` with a throttling `mixing_valve_mode`.
   - Required change: update `optimizer.py:6402` to `if mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode):` (or disposition it explicitly if intentionally deferred) and add a single-zone valved `_deferred_energy_cost` assertion in `tests/features_plan.py`.

2. `tests-red`: `tests / fast (3.14, 1/4)` failed (`4 of 3240 ENTITY CHECKS FAILED`, `evidence/fast-1-of-4-failures.txt`).
   - Adding 3 net lines to frozen `tests/features.py` (lines 76565-76578) took it from `106226` to `106229` lines, exceeding `tests/features_frozen_budgets.json`. That failure also cascaded into the `seam home`, `copy`, and `copy, aliases` null controls in `tests/entities.py`.
   - Required change: net the 3 lines out of `tests/features.py` or move the `#1736` assertion to a seam script (do not raise `tests/features_frozen_budgets.json` without budget-raise-gate).

## Notes (non-blocking)

Note: root-cause-unanswered: `tests / nightly-status` is completed failure (unrequired) and is not answered in the PR body `## Red checks`.
Note: carry-missing: `card_drift.mjs` `execFileSync` 1 MiB buffer failure on `heatpump-optimizer-card.js` (1,114,050 bytes) is dismissed in `## Forward-carry` rather than carried to a test-harness stage.
Note: pre-existing: `optimizer.py:5869` (`_replay_end_state`) still passes shipped `optimal_power` instead of received `heat_space` (outside `#4657`'s `predicted_cost` claim).
Note: ci-pending: at verdict snapshot (`evidence/ci-check-runs.txt`), `governance / instrument-self-tests`, `tests / closures`, `tests / coverage`, `tests / fast (3.14, 3/4, 4/4)`, and `tests / mutation-pins (1..4)` were still in progress. `tests / fast (3.14, 2/4)`, `tests / replay`, `tests / typing`, `tests / browser`, `tests / briefs`, `tests / arch-instrument`, `tests / closure-scope`, `arch-score`, `budget-raise-gate`, `governance / policy-docs`, `governance / env-matrix`, `governance / wave-script`, `hassfest`, `validate-hacs`, and `CodeQL` passed.

## Verified evidence

- Finder harnesses at baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` and head `b77631ceebb10bcb2868d236038d2ad798e071ff` (`evidence/harness-base.txt`, `evidence/harness-head.txt`; all 6 sha1sums match the PR body):
  - RESULT #4441 `silent_cap_reason.py`: `fuse_blamed` `32 -> 0`, `null_no_silent` `0 -> 0`, `fuse_true` `192 -> 192`.
  - RESULT #4362 `reason_flat_weather.py`: `breeze_flat_preheat` `172 -> 0` (`2.0:0,4.0:83,6.0:89 -> 2.0:0,4.0:0,6.0:0`), `scale_delta` `28 -> 0`, `null_calm_scale1` `0 -> 0`.
  - RESULT #4361 `opstate.py`: `schedule_step_power_missing_dhw` `24 -> 0` (`feat_tuya_dhw_min=13`, `feat_tuya_dhw_only=11` -> `0`), `schedule_step_power_other` `1 -> 1` (`coord_minimal=1`).
  - RESULT #4657 `predicted_cost_approach.py`: `winter_two_zone_no_dhw` `predicted` `56.49160736 -> 60.21254909` (`E_recv=60.21254909`, `space_recv_mismatch` `1 -> 0`); `shoulder` `4.784063962 == E_recv` (`0 -> 0`); `winter_single_dhw` `33.41403215 == E_recv` (`0 -> 0`).
  - RESULT #4661 `m3save_unvalved_buffer.py --steps 12`: `published_traj_len` `0 -> 97`, `gap_kwh_th` `-0.2976 -> 0.0000`, `gap_sek` `-0.2110 -> 0.0000`, `buffer_in_first_last` `[40.000,40.000] -> [40.000,39.689] C`.
  - RESULT #4660 `m3save_month.py --held-first --variants above --only no_valve:manual --jobs 1`: `store_gap_kwh_th` `18.257021 -> 0.0`, `store_gap_sek` `5.234478 -> 0.0`, `savings_sek` `728.29 -> 723.05`, `actual_sek` `905.58 -> 905.58`, `buffer_above_curve_cells_with_store_gap` `1 of 1 -> 0 of 1`.
- Mutation proof (`evidence/mutation-probes.txt`):
  - `tests/features_plan.py` `R12-SEAM-solver-publish` block: baseline rc=0, comment-only null control rc=0, 21/21 killed (18 diff-added unpinned mutants + `optimizer.py:5867 LINE_REVERT`, `quiet_windows.py:569 LINE_REVERT`, `coordinator.py:3269 STMT_DEL`), 0 survived.
  - `tests/features.py` `#1736` blocks: `coordinator.py:6222 BOOLOP` killed (rc=1, `def _r9egb1_caps_rig(` slice); `coordinator.py:6221 CLAMP_DROP` killed (rc=1, `tests/features.py:76378-76390` over-fuse check, `FAIL ... [[-6.7]]`).
  - `tests / mutation` red (`614` vs `594`, 20 diff-added) is explained by pending `mutation-autofix` pin; 20/20 diff-added mutants verified killed.
- Other checks (`evidence/adversarial-probes.txt`):
  - `VERSION` (`11.0.0`), `manifest.json`, and `RELEASE_NOTES.md` untouched.
  - `tests/structure.py` passed (`class_excess_loc=16434`, `max_class_loc=7440`, `module_excess_loc=21581`, earned by `-3` net lines in `HeatPumpOptimizerCoordinator._solve_record`).
  - 9 deleted `tests/mutation_ledger/killed_by/` files all anchored lines rewritten by `#4362`/`#4441`.
  - `tests/closure.py no-copies`, `tools/policy/agreement_py.py --run` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`), `tests/validate.py` (`NO ISSUES`), `tests/plan_view.py` (`OK`), `ref_privacy.py --check` (`0 refused`), `tmp_paths.py --check` (`0 refused`) all passed.
  - `#4771`: confirmed `tools/audit/classes/` contains no `n12_reason_misattribution` enumerator; `#4362` and `#4441` are both fixed and swept.
  - `#4657` seam rule (`paid_cost_of(` / `energy_cost_of(total_optimal_power`) checked; `optimizer.py:5867` and `dhw_planner.py:470` agree on received draw.
  - `#4362`, `#4441`, `#4361` (`ScheduleStep.dhw_power: float`), `#4661` adversarial probes passed; all 6 `narrative.TEMPLATES` languages and `card.js` `IDLE_FAMILY`/`IDLE_SUB_ORDER`/`IDLE_SUB_LINE` cover both new idle reasons.
  - `tests/golden.py` / `env_drift.py --all` not re-run locally (deferred to CI per `fix-review.md` step 11); `claimed_drift.txt` claims `mild_windy_rain` and `cool_rainy_summer`.
  - `tests/card.mjs` standalone run was interrupted after timeout; `tests / browser` passed in CI.
  - No new actuator refusal/hold/latch added.
