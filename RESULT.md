Fix done: 29ea5a44fd0ffb1d2d9e30649e387238424d36a6

# fix-r13-tank-recovery-3

Head 29ea5a44fd0ffb1d2d9e30649e387238424d36a6 on handoff-wip/r13-tank-recovery-3, one commit on ae08b9aed9. The branch merges with main at 1af297f6c8 without a conflict; main was not merged in. Main in every table is 1af297f6c8.

Blocking point 1 is repaired: the estimate takes its power from the planner's own `run_levels`. No house is under main or the base by more than 0.4 C, and none of those is near its need. Two things to know first:

- **Three houses are not strictly "none colder".** `combi_real` 54.6 against 54.7 on main (the same on the base), `fast_real` 54.0 against 54.2 and `min_power` 55.2 against 55.6 on the base. Each is 3.4 to 10.2 C above its need; the tank was warm earlier and coasts.
- **One of the review's long reheats still ends short: `long_uni` (uniform 300 l, 2 kW, -10 C), 50.7 against 51.2 C**, as the review's own one-change column has it. More lead does not close it (18 h: 51.0). The cause is not the estimate: with no draws the tank needs 12.5 h and the estimate says 13.6. `solve_bands` gives the plan its hot-water draws back when the reheat starts, not when people return, so the morning's draws are counted in an empty house and the tank stands still for two hours at 1.6 kW. In the harness the plant follows the plan, so those draws happen; in a real empty house they would not. Not changed, because the brief limits the repair to point 1. **It needs a destination:** `prepr.sh` refuses `Carry: #4749` (that group takes no carry), so BODY.md says none and it is reported here.

Other rows marked "under its need" are not colder than on main or the base: `night_return` (44.7 against 45.0, was 40.6), `offline` (42.6, was 36.0), `quiet` (36.2 on all three), `ret_now`, `ret_soon`, `ret_far` and `no_return` (as the base), and `sw_cleared` and `sw_later`, whose return was withdrawn or moved away. The causes of the first three were not traced.

## What changed

- `away.py`, `tank_recovery_hours`: divides by `run_levels(max, min, False, None, None)[0]`. It can be called as it stands, so there is no new owner and no second 0.8. The clamp flag does not enter the run power, and no per-step cap is known this early.
- `tests/features_dhw.py`: the tank is stepped at that power; new rows for a tank in tank and the 300 l uniform house; a new check that the pump's minimum and the 0.1 kW floor count too. The check for a pump too weak now uses the combi store, because the 0.1 kW floor makes the old separate tank a reheat of about 17 h, under the limit.
- `tests/features.py`: one existing check compares with 1.2 kW, not 1.5. `docs/how-it-works.md`: the sentence follows. The recorded equivalent mutant's reason names the new divisor and was measured again (240 pairs, 48 ties, 0 differ; a control differs on 48).

**The bound.** Against the run power the old upper bound of 40 % would have passed too; the rows lie 2 to 31 % over, so it is now 35 %. What is left over is the COP, taken at the reheat's end for all of it, most in mild weather. Over the 2700 setups of the sweep the most is 34 %.

**Failing first.** On the base two of the block's nine checks fail: the estimate's rows and the planner's level. The mutant that puts full power back fails the same two; a bare 0.8 fails the second.

## The sweep

2700 setups, tank stepped at the planner's level: 33 late past the hour of margin now, by 1.3 h at most and all with an estimate of 18 h or more; at least 369 with full power in the estimate. 87 more stand at the 24 h limit. The review's own `est2.py` steps at 0.8 of nameplate also where the pump's minimum is higher, and there reads 618 before and 255 now.

## Other readers of full power, or of 0.8

| Where | What | Changed |
|---|---|---|
| `away.py` `tank_recovery_hours` | the reheat's hours | yes |
| `boost.py` `overlay` | the power of a hot-water boost, `max(0.1, 0.8 * max)` | no: it orders a draw and estimates no time. It is a second 0.8 that leaves out the pump's minimum |
| `coordinator.py` `_fixed_mode_action` | the power of a pinned hot-water step, `0.8 * max` | no: the same |
| `thermal_model.py` `dhw_cap_per_cop_kw` | the outlet limit's ceiling on heat | no: what the pump can do at most |
| `thermal_model.py` `immersion_level_kw` | the meter reading that means an immersion heater | no: a limit over full power |
| `coordinator.py` `_max_pump_rise` | the fastest rise the pump can cause | no: an upper limit on purpose |
| `battery.py` `build` | the virtual battery's charge power, tank included | no: rated power shared with the rooms, no reheat time |

The planner (`dhw_planner.py`) takes `run_levels` everywhere. The card and the other docs assume no power for hot water.

## Houses: the review's table

Columns are main / base ae08b9aed9 / this commit. The last row is `long_uni` with 18 h of lead, added here.

| Case | Needs | Tank at return: main / base / now | Room: main / base / now | Energy, kWh: main / base / now | Cost: main / base / now | Starts: main / base / now | Note |
|---|---|---|---|---|---|---|---|
| glitch | 45.0 | 54.2 / 54.2 / 54.2 | 21.79 / 21.79 / 21.79 | 1.4 / 1.4 / 1.4 | 1.32 / 1.32 / 1.32 | 1 / 1 / 1 | every step as base |
| long_sep | 45.0 | 26.9 / 48.0 / 48.0 | 20.59 / 19.98 / 19.98 | 11.5 / 11.5 / 11.5 | 9.59 / 9.59 / 9.59 | 1 / 1 / 1 | every step as base |
| long_uni | 51.2 | 37.0 / 47.2 / 50.7 | 19.77 / 20.39 / 20.62 | 15.9 / 24.83 / 28.2 | 12.74 / 20.51 / 22.89 | 3 / 2 / 1 | under its need |
| long_uni_mild | 51.2 | 26.7 / 50.0 / 53.5 | 21.72 / 22.64 / 22.95 | 2.98 / 13.95 / 16.8 | 2.06 / 11.58 / 13.63 | 3 / 2 / 1 |  |
| null_home | 51.2 | 55.9 / 55.9 / 55.9 | 22.08 / 22.08 / 22.08 | 3.38 / 3.38 / 3.38 | 2.61 / 2.61 / 2.61 | 5 / 5 / 5 | every step as main |
| null_home_sep | 45.0 | 54.6 / 54.6 / 54.6 | 21.04 / 21.04 / 21.04 | 6.43 / 6.43 / 6.43 | 4.77 / 4.77 / 4.77 | 7 / 7 / 7 | every step as main |
| offline | 45.0 | 36.0 / 36.0 / 42.6 | 21.83 / 21.83 / 21.83 | 3.45 / 5.25 / 5.25 | 3.21 / 4.72 / 4.62 | 1 / 1 / 2 | under its need |
| restart_fast | 45.0 | 31.2 / 53.2 / 53.2 | 21.79 / 21.79 / 21.79 | 2.0 / 4.25 / 4.25 | 1.91 / 3.6 / 3.6 | 1 / 2 / 2 | every step as base |
| restart_mid | 45.0 | 36.3 / 53.1 / 55.0 | 21.83 / 21.83 / 21.83 | 2.4 / 3.45 / 3.57 | 2.19 / 3.0 / 3.04 | 1 / 2 / 4 |  |
| sensor_out | 45.0 | 36.3 / 53.1 / 55.0 | 21.83 / 21.83 / 21.83 | 2.4 / 3.45 / 3.57 | 2.19 / 3.0 / 3.04 | 1 / 2 / 4 |  |
| stale_cal | 45.0 | 36.3 / 53.1 / 55.0 | 21.87 / 21.87 / 21.87 | 5.03 / 5.3 / 5.32 | 4.17 / 4.2 / 4.2 | 4 / 5 / 6 |  |
| sw_cleared | 45.0 | 21.9 / 36.0 / 42.4 | 21.83 / 21.83 / 21.83 | 0.0 / 1.2 / 1.8 | 0.0 / 0.99 / 1.48 | 0 / 1 / 1 | under its need |
| sw_earlier | 45.0 | 36.3 / 42.8 / 48.3 | 21.83 / 21.83 / 21.83 | 2.4 / 3.0 / 3.3 | 2.19 / 2.7 / 2.93 | 1 / 1 / 1 |  |
| sw_home | 45.0 | 42.8 / 53.1 / 55.0 | 21.83 / 21.83 / 21.83 | 3.0 / 3.45 / 3.57 | 2.7 / 3.0 / 3.04 | 1 / 2 / 4 |  |
| sw_later | 45.0 | 21.9 / 36.0 / 42.4 | 21.83 / 21.83 / 21.83 | 0.0 / 1.2 / 1.8 | 0.0 / 0.99 / 1.48 | 0 / 1 / 1 | under its need |
| sw_later_little | 45.0 | 21.9 / 42.5 / 48.0 | 21.83 / 21.83 / 21.83 | 2.4 / 3.29 / 3.37 | 2.39 / 2.97 / 2.95 | 1 / 3 / 4 |  |
| sw_past | 45.0 | 42.8 / 53.1 / 55.0 | 21.83 / 21.83 / 21.83 | 3.0 / 3.45 / 3.57 | 2.7 / 3.0 / 3.04 | 1 / 2 / 4 |  |
| sw_plain | 45.0 | 36.3 / 53.1 / 55.0 | 21.83 / 21.83 / 21.83 | 3.45 / 3.6 / 3.72 | 3.21 / 3.14 / 3.19 | 1 / 3 / 5 |  |
| tit_3kw | 51.2 | 44.2 / 55.9 / 55.9 | 20.88 / 20.88 / 20.88 | 4.73 / 4.83 / 4.86 | 4.27 / 4.19 / 4.12 | 2 / 3 / 4 |  |
| uni300_3kw_m5 | 51.2 | 41.5 / 52.8 / 55.9 | 20.16 / 20.65 / 20.89 | 11.85 / 18.15 / 20.24 | 10.19 / 16.05 / 17.5 | 2 / 2 / 3 |  |
| uni500_2kw_5 | 51.2 | 31.2 / 49.5 / 53.0 | 20.59 / 22.07 / 22.46 | 6.55 / 22.01 / 26.4 | 4.98 / 18.18 / 21.37 | 5 / 3 / 1 |  |
| uni500_3kw_0 | 51.2 | 39.4 / 50.6 / 54.7 | 20.41 / 21.35 / 21.89 | 13.62 / 24.42 / 30.27 | 10.12 / 20.3 / 24.98 | 3 / 3 / 2 |  |
| uni500_3kw_m10 | 51.2 | 44.5 / 47.4 / 52.0 | 19.44 / 19.68 / 20.01 | 33.59 / 37.32 / 43.0 | 27.64 / 30.69 / 34.55 | 3 / 3 / 1 |  |
| uni_fan2z | 51.2 | 32.3 / 55.5 / 55.9 | 21.75 / 22.09 / 22.17 | 3.56 / 8.3 / 8.42 | 3.44 / 7.49 / 7.31 | 3 / 4 / 5 |  |
| uni_outlet58 | 51.2 | 32.3 / 53.5 / 55.9 | 21.79 / 21.95 / 22.02 | 3.56 / 9.14 / 9.45 | 3.44 / 8.34 / 8.32 | 3 / 3 / 4 |  |
| uni_rad | 51.2 | 40.1 / 54.6 / 55.9 | 20.98 / 21.81 / 21.95 | 6.02 / 10.82 / 11.16 | 5.68 / 9.66 / 9.66 | 3 / 3 / 3 |  |
| uni_silent | 51.2 | 30.1 / 49.2 / 53.2 | 21.75 / 21.92 / 21.98 | 2.77 / 6.97 / 8.17 | 2.75 / 6.62 / 7.61 | 3 / 3 / 3 |  |
| long_uni_18h | 51.2 | 45.0 / 47.3 / 51.0 | 18.99 / 19.31 / 19.71 | 21.47 / 25.45 / 30.45 | 17.27 / 21.14 / 25.56 | 3 / 3 / 3 | under its need |

Starts mostly rise by one or two where the tank is warm earlier and is then topped up, as on any day. Largest rise against the base: `uniform_flow_out0` 3 to 6 and `min_power` 1 to 4; against main `sw_plain` 1 to 5. Four long reheats of the review's table, 2 to 3 starts on the base, now run in one.

## Houses: round 1

| Case | Needs | Tank at return: main / base / now | Room: main / base / now | Energy, kWh: main / base / now | Cost: main / base / now | Starts: main / base / now | Note |
|---|---|---|---|---|---|---|---|
| cold_day | 45.0 | 55.0 / 55.0 / 55.0 | 15.42 / 15.42 / 15.42 | 33.47 / 33.47 / 33.47 | 27.13 / 27.13 / 27.13 | 6 / 6 / 6 | every step as base |
| cold_day_weak | 45.0 | 55.0 / 55.0 / 55.0 | 17.5 / 17.5 / 17.5 | 25.14 / 25.14 / 25.14 | 20.38 / 20.38 / 20.38 | 7 / 7 / 7 | every step as base |
| cold_warm_combi | 51.2 | 48.5 / 55.9 / 55.9 | 21.47 / 21.49 / 21.49 | 6.17 / 6.24 / 6.24 | 5.5 / 5.43 / 5.43 | 4 / 6 / 6 | every step as base |
| cold_warm_room | 45.0 | 31.9 / 49.7 / 53.4 | 20.88 / 20.83 / 20.82 | 9.65 / 11.45 / 12.68 | 8.53 / 9.92 / 10.93 | 1 / 2 / 2 |  |
| cold_warm_room_weak | 45.0 | 30.3 / 49.0 / 52.1 | 21.92 / 21.92 / 21.91 | 4.95 / 6.84 / 7.11 | 4.52 / 5.77 / 5.93 | 1 / 3 / 2 |  |
| combi_below_weak | 51.2 | 32.0 / 54.2 / 55.9 | 21.81 / 21.95 / 22.01 | 5.12 / 7.89 / 8.0 | 4.6 / 6.81 / 6.67 | 3 / 5 / 6 |  |
| combi_real | 51.2 | 54.7 / 54.6 / 54.6 | 21.78 / 21.79 / 21.79 | 3.84 / 3.85 / 3.85 | 3.37 / 3.34 / 3.34 | 5 / 6 / 6 | colder than main, every step as base |
| combi_real_cold | 51.2 | 55.9 / 55.9 / 55.9 | 19.02 / 19.02 / 19.02 | 39.21 / 39.21 / 39.21 | 31.99 / 31.99 / 31.99 | 9 / 9 / 9 | every step as base |
| combi_real_dear | 51.2 | 55.9 / 55.9 / 55.9 | 21.77 / 21.77 / 21.77 | 3.45 / 3.45 / 3.45 | 1.72 / 1.72 / 1.72 | 3 / 3 / 3 | every step as base |
| cool_shared | 45.0 | 55.0 / 55.0 / 55.0 | 19.75 / 19.75 / 19.75 | 6.08 / 6.08 / 6.08 | 4.45 / 4.45 / 4.45 | 4 / 4 / 4 | every step as base |
| dear | 45.0 | 36.2 / 53.1 / 55.0 | 21.74 / 21.74 / 21.74 | 3.3 / 3.45 / 3.41 | 1.65 / 6.23 / 6.85 | 3 / 2 / 3 |  |
| dear_strong | 45.0 | 55.0 / 55.0 / 55.0 | 21.74 / 21.74 / 21.74 | 2.5 / 2.5 / 2.5 | 1.25 / 1.25 / 1.25 | 5 / 5 / 5 | every step as base |
| fast_real | 45.0 | 40.5 / 54.2 / 54.0 | 21.74 / 21.74 / 21.74 | 3.45 / 3.74 / 3.76 | 2.96 / 3.13 / 3.1 | 2 / 3 / 3 | colder than base |
| groups | 45.0 | 36.2 / 53.1 / 55.0 | 21.51 / 21.51 / 21.51 | 4.05 / 4.5 / 4.47 | 3.59 / 3.85 / 3.76 | 2 / 2 / 3 |  |
| hold | 45.0 | 36.2 / 53.1 / 55.0 | 21.74 / 21.74 / 21.74 | 4.05 / 4.5 / 4.47 | 3.59 / 3.85 / 3.76 | 2 / 2 / 3 |  |
| hyg_due | 45.0 | 57.9 / 57.9 / 57.9 | 21.74 / 21.74 / 21.74 | 5.04 / 5.04 / 5.04 | 3.56 / 3.56 / 3.56 | 2 / 2 / 2 | every step as base |
| hyg_due_strong | 45.0 | 56.8 / 56.8 / 56.8 | 21.74 / 21.74 / 21.74 | 3.6 / 3.6 / 3.6 | 2.37 / 2.37 / 2.37 | 2 / 2 / 2 | every step as base |
| just_warm | 45.0 | 53.6 / 53.6 / 53.6 | 21.74 / 21.74 / 21.74 | 2.68 / 2.68 / 2.68 | 2.17 / 2.17 / 2.17 | 2 / 2 / 2 | every step as base |
| layered_cold | 51.2 | 54.6 / 54.6 / 54.6 | 17.25 / 17.25 / 17.25 | 31.91 / 31.91 / 31.91 | 25.85 / 25.85 / 25.85 | 10 / 10 / 10 | every step as base |
| layered_small | 51.2 | 55.9 / 55.9 / 55.9 | 21.76 / 21.76 / 21.76 | 2.6 / 2.6 / 2.6 | 2.27 / 2.24 / 2.24 | 5 / 6 / 6 | every step as base |
| layered_weak | 51.2 | 45.1 / 55.8 / 55.8 | 21.78 / 21.78 / 21.78 | 3.48 / 3.56 / 3.57 | 3.09 / 3.07 / 3.03 | 3 / 6 / 7 |  |
| min_power | 45.0 | 35.6 / 55.6 / 55.2 | 21.55 / 21.55 / 21.55 | 4.55 / 4.66 / 4.77 | 3.1 / 3.59 / 3.8 | 1 / 1 / 4 | colder than base |
| moved_earlier | 45.0 | 36.2 / 48.3 / 48.3 | 21.74 / 21.74 / 21.74 | 4.05 / 4.05 / 4.05 | 3.59 / 3.47 / 3.47 | 2 / 2 / 2 | every step as base |
| moved_later | 45.0 | 36.2 / 50.4 / 53.5 | 21.65 / 21.65 / 21.65 | 3.84 / 4.37 / 4.65 | 2.92 / 3.4 / 3.62 | 2 / 4 / 5 |  |
| night_return | 45.0 | 21.8 / 40.6 / 44.7 | 21.74 / 21.74 / 21.74 | 1.2 / 3.0 / 3.55 | 0.72 / 2.37 / 2.87 | 1 / 2 / 2 | under its need |
| no_dhw | None | 22.0 / 22.0 / 22.0 | 21.74 / 21.74 / 21.74 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0 / 0 / 0 | every step as base |
| no_return | 45.0 | 21.8 / 21.8 / 21.8 | 21.74 / 21.74 / 21.74 | 3.6 / 3.6 / 3.6 | 3.21 / 3.21 / 3.21 | 1 / 1 / 1 | under its need, every step as main |
| present | 45.0 | 54.2 / 54.2 / 54.2 | 21.74 / 21.74 / 21.74 | 2.34 / 2.34 / 2.34 | 1.62 / 1.62 / 1.62 | 6 / 6 / 6 | every step as main |
| q15_1kw_500 | 45.0 | 29.0 / 52.4 / 52.4 | 21.79 / 21.79 / 21.79 | 1.5 / 5.25 / 5.25 | 1.42 / 4.49 / 4.49 | 1 / 1 / 1 | every step as base |
| q15_combi | 51.2 | 39.9 / 54.7 / 55.9 | 21.82 / 21.82 / 21.82 | 1.95 / 3.09 / 3.01 | 1.81 / 2.73 / 2.59 | 2 / 3 / 3 |  |
| q15_fast | 45.0 | 40.5 / 54.0 / 55.3 | 21.91 / 21.91 / 21.91 | 1.8 / 2.62 / 2.55 | 1.48 / 2.03 / 1.91 | 1 / 2 / 2 |  |
| q15_weak | 45.0 | 36.3 / 53.1 / 55.0 | 21.91 / 21.91 / 21.91 | 1.8 / 3.3 / 3.26 | 1.48 / 2.58 / 2.49 | 1 / 1 / 2 |  |
| quiet | 45.0 | 36.2 / 36.2 / 36.2 | 21.74 / 21.74 / 21.74 | 4.05 / 4.05 / 4.05 | 3.59 / 3.59 / 3.59 | 2 / 2 / 2 | under its need |
| quiet_silent | 45.0 | 40.9 / 54.9 / 55.0 | 21.74 / 21.74 / 21.74 | 4.31 / 4.56 / 4.6 | 3.64 / 3.87 / 3.84 | 3 / 2 / 3 |  |
| ret_far | 45.0 | 21.9 / 21.9 / 21.9 | 21.91 / 21.91 / 21.91 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0 / 0 / 0 | under its need, every step as main |
| ret_now | 45.0 | 29.2 / 29.2 / 29.2 | 22.0 / 22.0 / 22.0 | 3.48 / 3.48 / 3.48 | 2.52 / 2.52 / 2.52 | 1 / 1 / 1 | under its need, every step as base |
| ret_past | 45.0 | 36.3 / 53.1 / 55.0 | 21.91 / 21.91 / 21.91 | 3.74 / 4.04 / 4.01 | 3.2 / 3.24 / 3.16 | 2 / 4 / 5 |  |
| ret_soon | 45.0 | 36.4 / 42.9 / 42.9 | 21.98 / 21.98 / 21.98 | 3.53 / 3.75 / 3.75 | 2.63 / 2.73 / 2.73 | 2 / 2 / 2 | under its need, every step as base |
| schedule | 45.0 | 36.2 / 53.1 / 54.7 | 21.74 / 21.74 / 21.74 | 4.04 / 4.11 / 4.14 | 3.77 / 3.65 / 3.61 | 3 / 4 / 4 |  |
| sep_1kw_500 | 45.0 | 28.9 / 52.3 / 52.3 | 21.45 / 21.45 / 21.45 | 4.0 / 5.6 / 5.6 | 3.15 / 4.18 / 4.18 | 1 / 3 / 3 | every step as base |
| sep_mid | 45.0 | 55.0 / 55.0 / 55.0 | 21.74 / 21.74 / 21.74 | 3.31 / 3.35 / 3.35 | 2.76 / 2.75 / 2.75 | 2 / 3 / 3 | every step as base |
| sep_strong | 45.0 | 55.0 / 55.0 / 55.0 | 21.74 / 21.74 / 21.74 | 3.11 / 3.11 / 3.11 | 2.58 / 2.58 / 2.58 | 3 / 3 / 3 | every step as base |
| sep_weak | 45.0 | 36.2 / 53.1 / 55.0 | 21.74 / 21.74 / 21.74 | 4.05 / 4.5 / 4.47 | 3.59 / 3.85 / 3.76 | 2 / 2 / 3 |  |
| slow_real | 45.0 | 32.6 / 46.7 / 50.5 | 21.74 / 21.74 / 21.74 | 4.48 / 4.92 / 5.1 | 4.04 / 4.28 / 4.39 | 2 / 3 / 2 |  |
| tank40 | 45.0 | 49.8 / 49.8 / 54.5 | 21.74 / 21.74 / 21.74 | 2.7 / 2.7 / 3.16 | 2.2 / 2.2 / 2.61 | 2 / 2 / 2 |  |
| tank_in_tank | 51.2 | 50.6 / 55.9 / 55.9 | 21.74 / 21.74 / 21.74 | 3.49 / 3.54 / 3.54 | 3.1 / 3.04 / 3.04 | 4 / 6 / 6 | every step as base |
| two_zone | 45.0 | 36.2 / 53.1 / 55.0 | 21.58 / 21.58 / 21.58 | 4.05 / 4.5 / 4.47 | 3.59 / 3.85 / 3.76 | 2 / 2 / 3 |  |
| unasked | 51.2 | 50.6 / 55.9 / 55.9 | 21.78 / 21.78 / 21.78 | 3.46 / 3.52 / 3.52 | 3.08 / 3.03 / 3.03 | 4 / 6 / 6 | every step as base |
| uniform | 51.2 | 50.6 / 55.9 / 55.9 | 21.74 / 21.74 / 21.74 | 3.49 / 3.54 / 3.54 | 3.1 / 3.04 / 3.04 | 4 / 6 / 6 | every step as base |
| uniform_below | 51.2 | 32.0 / 54.2 / 55.9 | 21.77 / 21.91 / 21.97 | 5.12 / 7.89 / 8.0 | 4.6 / 6.81 / 6.67 | 3 / 5 / 6 |  |
| uniform_flow | 51.2 | 32.3 / 55.5 / 55.9 | 21.75 / 21.92 / 21.98 | 3.57 / 7.97 / 8.12 | 3.58 / 7.47 / 7.32 | 3 / 3 / 4 |  |
| uniform_flow_big_pump | 51.2 | 40.7 / 55.9 / 55.9 | 21.91 / 21.96 / 21.99 | 6.74 / 8.68 / 8.74 | 5.82 / 7.13 / 7.05 | 3 / 3 / 4 |  |
| uniform_flow_out0 | 51.2 | 32.3 / 54.2 / 55.9 | 22.07 / 22.41 / 22.57 | 5.26 / 11.53 / 11.69 | 5.1 / 10.57 / 10.31 | 3 / 3 / 6 |  |
| very_fast | 45.0 | 31.0 / 54.4 / 54.4 | 21.45 / 21.45 / 21.45 | 3.65 / 4.48 / 4.48 | 2.85 / 3.34 / 3.34 | 2 / 3 / 3 | every step as base |
| warm_tank | 45.0 | 55.0 / 55.0 / 55.0 | 21.74 / 21.74 / 21.74 | 2.15 / 2.15 / 2.15 | 1.65 / 1.65 / 1.65 | 2 / 2 / 2 | every step as base |
| wood_coil | 45.0 | 36.2 / 53.1 / 55.0 | 21.74 / 21.74 / 21.74 | 4.05 / 4.5 / 4.47 | 3.59 / 3.85 / 3.76 | 2 / 2 / 3 |  |

## Null control

With nobody away the plans are byte-identical to main: `harness/nullhash.py` hashes every numeric array of every solve, unrounded. `null_home` (combi store) ad49620726732b06 and `null_home_sep` (separate tank, -3 C) 5f9a528e4d2a2aa5 on main, base and this commit, 12 solves each. The hash does move where it should: `sw_plain`, a house that is away, reads three different values. `present` of round 1 agrees with main in every printed row.

## Tests

- The gate's list for this diff is 35 scripts (`tests/closure.py select`), run on this head with `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=origin/main`: all 35 pass. `card_drift.mjs` first failed because it ran before `plan_view.py`, whose output it reads; run after it: identical in all 50 states. `features.py`: 6440 checks; `features_dhw.py`: 226; `entities.py`: 3498; `harness_headers.py` alone under the gate lease: 120. `typing_ruler.py`, which the review saw fail on main, passes here.
- Mutants: `mutant_run.py --probe` proves `away.py:312 CONST_SWAP` and `coordinator.py:6907 LINE_REVERT`; 11 by hand (`harness/mut3.py`) and the guard in `solve_bands` (`features_actuation.py`, 1 of 740), all killed; the control is green. The guard for a house without hot water (`away.py:303`) was not mutated again; its line and its check in `features.py` are unchanged.
- Architecture score dS +0.0000. `VERSION`, manifest, notes, budgets, claim files, scopes: untouched.
- `prepr.sh` on BODY.md: rc 0. It ran scoped (its log says both code steps were skipped). The red history was not read here (`boxlint`).
- The `mutation` check will be red until `mutation-autofix` pins the sites under `## Unpinned sites`.
- Not run: `tests/run.sh` as one run; the scripts were run one by one, up to four at a time.

## Files

`harness/runall.py` runs cases over trees named tmain, tbase and tfix beside it; `table.py` makes the tables; `house2.py`, `cases2.py`, `rig.py`, `cut.py` are the second review's, `house.py` and `cases.py` the first's; `est3.py`, `mut3.py`, `nullhash.py`, `tie.py`, `cases_18h.py` are new.
