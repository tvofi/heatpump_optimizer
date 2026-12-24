Fix review: blocked 5f4e25bbdb8c030cd5a202d8cb5e9246d4e1c3f0 class-open: optimizer.py _power_to_setpoints, _zone_setpoints, _idle_action and coordinator.py _fold_away still read one band for the whole plan; the room set-point written during a setback rises from 16.0 to 19.0 °C

R12-SEAM-modes-F, first review. Head measured: 5f4e25bbdb8c030cd5a202d8cb5e9246d4e1c3f0, the body's head. Merge base 7e94959af0a127d22db05755fe12af788637afbf. Main read at b669484abf32c74ee2fb01b441fda0407ac87a36.

## Blocking

**B1. A setback with its return in the plan raises the set-point the integration writes.**
`solve_bands` now puts the configured fields in the solve's config and the set-back ones in `away_band`. Only `_build_comfort_bounds` and the why-now drops read them through `in_force_at`. `_power_to_setpoints` and `_zone_setpoints` map power onto `config.min_temp` to `config.max_temp`, so every step before `away_until` is mapped from the configured floor. `optimal_setpoints` is what `pump_arbiter._space_target` writes to a set-point entity declared as indoor (`climate.set_temperature`, `number.set_value`).

Measured with my own harness (not the finder's): a real solve, then `_space_target`, with the entity's range and the clamp stubbed. Configured floor 19, away target 16, room 18.0 °C, flat price. The plan's power now is 0.00 kW in every away row.

| state | base | head |
|---|---|---|
| away, no return | 16.0 | 16.0 |
| away, return in 30 h (past the plan) | 16.0 | 16.0 |
| away, return in 23 h | 16.0 | **19.0** |
| away, return in 12 h | 16.0 | **19.0** |
| home (null control), no valve / buffer store | 23.0 / 19.7 | 23.0 / 19.7 |

The away rows read the same with no valve and with a buffer store. The action's set-point moves the same way (16.0 to 19.0, return in 20 h and in 6 h, room 20.5 °C) for space only, hot water, two-zone and buffer store.
Consequence, reasoned from the write and not measured on a pump: with the room at 18 °C, a pump that regulates on this set-point is asked for heat in steps the plan holds off. That starts when the return comes inside the plan, where the base kept 16 °C until recovery. Installs with a flow or return set-point do not take this path. No check in the diff reads a set-point with `away_until` set.
To close: map each step's power onto the band in force at that step, in both functions and in `_idle_action` (`target_temp`), with a check on the written value before and after `away_until`. `_zone_setpoints` only reaches sensors, and `_idle_action` serves an empty plan or a clock before it.
Carry: R12-SEAM-modes-F

**B2. The published floor is not the solve's floor during recovery.**
`_fold_away` returns early on `away_recovery_active`. With recovery active and the return 6 h away, the solve's floor now is 16.0 at the head (19.0 at the base). The view publishes no `min_temperature` of its own in either case, so the payload keeps the configured 19.0. That was right at the base and is wrong at the head: the function's docstring promises the floor the plan solved against. The setback also stops being named (`configured_min_temperature` is absent).
Carry: R12-SEAM-modes-F

**Why the class is open.** The body's rule greps the calls `_setback_target(`, `solve_bands(`, `floor_drop_c(`, `_whatif_banded(`, `get_temp_bounds(`, `get_comfort_temp(`. It does not reach direct reads of the scalars `min_temp` and `target_temp`, nor readers of `recovery_active`. The next head's rule should cover both and give each site a disposition. The other `config.target_temp` readers I read in `optimizer.py` (settlement caps, the store's hold demand, the solar share) value heat over the whole horizon or at its end; I found no defect there.
Carry: R12-SEAM-modes-F

**B3. Metric: the `max_class_loc` record is a line join.**
7381 to 7379 comes wholly from putting `override.pinned_step_count(CHANNEL_SPACE, step_starts)` on one line. With only that call wrapped again, `tests/structure.py` reads `max_class_loc` 7381, `class_excess_loc` 16296 and `module_excess_loc` 21447. No coordinator code left the class. Restore the wrap and leave `max_class_loc` at its old record, or lower it by moving code. The rest of the two excess drops (10 and 5 lines) survives the re-wrap.
Carry: R12-SEAM-modes-F

## Verified

- **D6-s11-14**, the finder's `v_recovery.py` (sha1 9b1274873e5e) at both ends reproduces the body's figures: base 7.87, 10.00 and 10.00 kWh in the first 2 h at rooms 18.6, 18.0 and 17.0 °C, with 19.83, 19.58 and 18.75 °C at the return; head 0.84 kWh and 19.06 °C at 18.6, 5.07 kWh and 19.07 °C at 18.0, 10.00 kWh and 18.75 °C at 17.0.
- **D5-s4-04 lead 2**, the finder's `h_opt.py`: 35 false at the base, 34 at the head; `_co_optimize` returns `optimal`.
- **D6-s4-01, D6-s9-01**: `h_plan.py` runs at both ends; it is flat by the body's account. The companion `tests/manual_plan.py` passes at the head.
- **Setups and null control**: `solve_bands` gives the same solve at both ends when home, away with no return, and with a return past the plan, for space only, hot water, two-zone and buffer store: same energy, cost and lowest room temperature.
- **Room list**: `rooms._comfort_at` reads the solve's config without `in_force_at`, but `rooms.gate` gives no lift while away is active, so it is not reached.
- **Mutation**: the body's named mutant is killed by `tests/features_actuation.py`. Mine are killed too: the failed-status guard in `_co_optimize` removed (`tests/features_model.py`), and the not-run filter inverted together with the requested expiry dropped (`tests/manual_plan.py`).
- **Suites at the head**: `features_actuation.py`, `features_model.py`, `manual_plan.py`, `structure.py` and `card.mjs` pass. `features.py`, `entities.py`, `guard_pins.py` and `features_plan.py` pass too.
- **Claims**: neither claim file, no golden, `VERSION`, manifest version or notes heading is touched. `env_drift.py --all` against the merge base: no unclaimed drift over 57 scenarios, no stale fixture.
- **Ratchets re-recorded**: `structure.py` passes at the head and on the merge with main. See B3 for what the record is made of.

## Main and D5 s2

The head merges cleanly with main at b669484abf; `git merge-tree --write-tree` exits 0 and the merge driver resolves `tests/structure_budgets.json`. The driver's sums must be re-run by the gate before a push.
D5 s2, `check_scopes.py`, cap 4500: 4501 at the merge base with its own scope file (the red is main's own), 4336 at the head, 4368 on main now, 4375 on the merge. #4878 and #4859 have both landed on main, so the cap is no longer over there. The branch's `scopes.json` change is already main's: the merge leaves that file as main has it.

## Notes

Note: not-run-shared-step: `record_solve` tests each channel's power alone against the pump's total running floor (0.1 kW). A space step of 0.08 kW beside 2.0 kW of hot water is listed in `not_run_space`, while `channel_heating_steps` calls the same step heating. Passing the other channel, as that function takes it, would agree with the plan's own rule. The step size was set by hand; I did not find a solve that produces one.
Carry: R12-SEAM-modes-F

Note: no-ci: there is no pull request yet, so no check run was read for this head.
Carry: dismissed: handoff review before the pull request exists
