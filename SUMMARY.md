STATUS: FINAL
# D16 slice 1 of 3: seat s1 (steps M1 universe, M2 value), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

## Coverage
- Enumerator: `python3 tools/audit/enumerate.py d16-writes --cells`. It lists 47 sites × 14 states, and the run gave **universe=658 examined=658**.
- Every cell has one row in `ledger.tsv` (cell, verdict, evidence). The per-sub-seat ledgers are in `harnesses/*_ledger.tsv`.
- Verdict counts:

| verdict | cells |
|---|---|
| held | 250 |
| gates-no-write (reason given per row) | 365 |
| not-applicable (reason given per row) | 26 |
| finding | 9 |
| not_reached | 8 |

- M1, enumerator completeness. A grep of the package finds 11 `services.async_call` sites and the enumerator lists 10. The one left out is coordinator.py:6864 `weather.get_forecasts`, a read-only domain that is excluded on purpose. All 37 `log_held` call sites match. `enumerate.py --self-test` passed. Result: no missed writer.

## Findings: 3 (`findings.jsonl`)
Each finding's harness and perturbation were run by its sub-seat, and both readings were re-run by this seat:
- **D16-k1-1 (high).** Under the update-failure hold (coordinator.py:11074), and under the price latch's UpdateFailed, a stale plan is never handed back to the baseline row.
  - Harness: `c_values.py`.
  - Unedited: `update_fail_stale_baseline_miss=2`. Perturbed with `--perturb fix_update_handback`: `0`.
  - Null control: `solve_fail_stale_baseline_miss=0`.
- **D16-k1-2 (medium).** On an isolated both step, the heating leg is dropped by float noise at the SPLIT_MIN_MINUTES boundary (duty_legs.py:183/226). The step is then served as hot water for the whole step at 44 of 96 positions.
  - Harness: `a_values.py`.
  - Unedited: `both_isolated_whole_dhw_indices=44`, `total_violations=2`. Perturbed with `--split-tol`: `0` and `0`.
  - Null control: `--k=1`.
- **D16-k1-3 (medium).** In the `baseline` state (stale plan), the heat-curve displace (the ECL110 topics and number.offset) is not restored. The cause is that the heat_curve.py consumers are registered without `stale=True`.
  - Harness: `b_stale_displace.py`.
  - Unedited: `displaced_after_letgo=12`. Perturbed with `--perturb stale_register`: `0`.
  - Null controls: `null_freq_valve_not_handed_back=0`, `null_fresh_plan_not_at_plan_displace=0`.

To run them: the harnesses are in `harnesses/` on this ref. Copy them to `dev/audit/rounds/round12/D16/` in a worktree at the baseline and run from its root with `PYTHONPATH=tests/hastub`. `b_*` harnesses import `b_rig.py`.

## Brief perturbations
- **P2** (the arbiter docstring row for a house-only step and `_mode_for` edited together to allow the tank, in memory): violations go from 2 to 16. The 14 new reds are min-cold-tank, partial, full, boost-partial, restart, upgrade and unavailable, each in the flow and indoor configs.
- **Null controls:** the docstring edited alone gives 2, and the unedited tree gives 2. Those 2 are finding D16-k1-2 alone.
- **P1** (step selection moved one step late) is graded under step 3, which is owned by seat s2.

## Owed cells (all held)
- **boost-partial:** water goes to 63 (the entity's max), indoor to 23, ECL to 20, offset to +3. All are the top of their band.
- **min-cold-tank:** tank at 20 °C, mode stays Heating, DHW set-point stays at the configured 50, indoor = optimal_setpoints[k], water 35 is above the do-not-heat value of 25.
- **disinfection:** the tank write reaches 60, which equals the target. `dis_completed_before_target=0` and `dis_completed_at_target=1`.
- **Value bounds:** every write in every state lies inside the entity's min/max/step or its option list.

## Non-findings (selected, with numbers)
- **Solve-failure hold:** `solve_fail_step_mismatch=0` against plain indexing, and 0 differences held vs unheld over 11 states.
- **Water set-point vs booked power:** non-decreasing, 35, 45, 55 as booked kW rises.
- **Frequency law:** 0 bad values over all states.
- **Valve clamp:** 31.6 is written as 30, and 12.4 as 15.
- **Restart, and upgrade from the v10.4.21 store:** all `bad_*=0`.
- **Unavailable entity:** no write is recorded while unavailable, and the partial row is written once the entity is back.

## Interpretation notes (cells rowed not-applicable)
- Under `observe` and duty-mode `off`, `switch.hp` is still switched by the plan. translations/en.json:1691 documents this.
- Under observe, the ECL topics, offset and vvc keep writing, because they have no observe mode (`pump_duty_mode` only governs pump_arbiter, pump_arbiter.py:438).
- These were read as outside the row's scope, not as findings. Leads: D17 for the vvc and offset behaviour, and seat s3 (restore) for these too.

## Leads (not findings; no harness verdict)
- **s3 restore:** after the integration's Off, `switch.dis` stays on (`lead_off_dis_left_on=1`). `LegionellaGuard._program_held` holds it on, and no off_restore consumer covers it.
- **D17:** the cooling-return `write_mode` (pump_mode.py:378) still writes under duty mode observe and off. Its gate list (supply_hold.py:295-305) does not include the duty mode.
- **D0:** whether a real solve books space power on steps that the minimum legs turn into hot water.

## Coverage gaps
- **8 cells not_reached:** the restart and upgrade cells of coordinator.py:671/2219/2389/11074. The c harness does not drive a reload.
- **coordinator.py:2219/2389 timeouts:** graded through the injected solve failure, not at the timeout itself.
- **heat_curve.py:581:** the active path was not driven; its gating was checked by code read.
- **pump_arbiter.py:565:** the latched branch (an indoor entity whose min is above the room target) was not run.
- **unavailable:** only the set-point entity was made unavailable, not the select.

DX0: 0.
