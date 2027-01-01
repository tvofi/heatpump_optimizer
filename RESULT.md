Fix review: request_changes 20957512e7bdebd43e19da6d48e842a208ad6b78 class-open: axis d12 unenumerated (main fuse that caps the hot-water charge under half of the pump's maximum)

Round 1. Merge base 2c64fe34c4503cd03de6a694d60c81cb6c48ed44. Reviewed detached at the commit, with a harness of the reviewer's own (real solves, simulated solve time, the package's own thermal model). It is not the finder's: the issue names none. No real pump or Home Assistant.

## Blocking

**B1. A running charge is stopped by every slow plan where a main fuse caps it under half of the pump's maximum.**
`solve_lead.hot_water_off` counts a step as idle when the plan in force runs under `p_max / 2` there. With `main_fuse_amperes` giving 2.1 kW on a 5 kW pump, a full charge is 2.1 kW, so it is always "idle". Each new plan bans the running quarter and stops the charge when it lands; the next one does it again.

200 l tank at 44 °C at 17:00, window 17 to 21, a plan every 15 minutes, 3 hours simulated, cap 2.1 kW:

| Solve, min / asked, min past the quarter | Under 45 °C, min: main | here | Hot-water starts: main | here | 18:00 °C: main | here |
|---|---|---|---|---|---|---|
| 0.3 / 0 | 6 | 6 | 3 | 3 | 53.8 | 53.8 |
| 2 / 8 | 21 | 90 | 3 | 11 | 51.7 | 42.1 |
| 8 / 0 | 18 | **180** | 3 | 11 | 52.1 | 39.2 |
| 8 / 3 | 22 | 82 | 3 | 11 | 51.4 | 42.0 |
| 8 / 8 | 30 | 30 | 3 | 3 | 50.1 | 50.1 |
| 14 / 0 | 27 | 63 | 2 | 9 | 50.7 | 44.4 |
| 14 / 3 | 32 | 32 | 2 | 3 | 49.9 | 49.9 |

- Executed hot water, 8 / 0, first hour: main `0.0x8 2.1x52`; here `0.0x15 2.1x8 0.0x7 2.1x8 0.0x7 2.1x8 0.0x7` (kW x minutes).
- Seen in the solve: at 17:15, 17:30 and 17:45 the plan in force runs 2.1 kW, the held value is 2.1, the step is masked off and the new plan books 0 there.
- The row repeats exactly on both trees.
- Cause test: with only `p_max / 2` changed to `p_max / 4` the same row gives 57 min and 2 starts. So the threshold causes the stopping and starting, but not the whole gap to main's 18.
- Around the threshold, 8 / 0: cap 2.4 kW gives 118 min here against 16; 2.6 kW gives 38 against 15; 3.2 kW gives 30 against 13. What remains above the threshold was not isolated; part of it is the first charge waiting 15 minutes here against 8 on main.
- Silent mode cannot go under 0.6 of the maximum, so it does not cross the threshold (32 min here, 13 on main). The fuse is the only path found that does.

This is the issue's own harm, a tank cold through its window, in houses that did not have it to this degree. What is asked: a step in which the plan in force runs a charge stays open at whatever power that charge has, and the closed loop is shown for a house whose fuse lowers it. Lowering the constant alone is not enough, as the cause test shows.
Carry: #5065

**B2. The "main fuse" house of the new test arms no fuse.** `_LL_HOUSES` sets `main_fuse_a`; the option is `main_fuse_amperes`. Run as written, `power_caps_extra` is None. With the right key its 22 A gives 5.06 kW, over the pump's 5.0, so it would not bind either. BODY.md's statement that the rule is checked with a main fuse guard is therefore not true of this head, and B1 went unseen.
Carry: #5065

**B3. No test fails when the pipeline holds to no plan at all.** Reviewer's mutant: in `_plan_and_commit`, `held_record(..., None, now, ...)` in place of `self.hub.result`. `tests/guard_pins.py` stays green, 1212 checks, and so do all 10 checks of the new section. That a charge already running is kept through the coordinator, which is what B1 breaks, has no check.
Carry: #5065

## The points

1. **Fault reproduced.** Merge base: one full quarter of hot water (1.0 kWh) is booked in a quarter over at landing in all 9 rows of 20 where the plan lands after it; first charge 34 to 45 min after the request. Commit: 0 kWh in all 20 rows, first charge 8 to 27 min after the request in those 9. The reported fault is repaired in an uncapped house.
2. **Cause.** Owned in the right place (pipeline, one module, both legs), and the plan's start does not move. The `p_max / 2` test is the part that does not hold: B1.
3. **Null controls.** Nine houses at 20-second solves (one zone, two zones, no hot water, commanded valve on a store, hand-set valve, a second store on wood, combi, levels held to the floor, main fuse at 2.1 to 2.3 kW): every schedule, temperature and cost equal, largest difference 0.0. The same nine at 480 s, where the rule acts: predicted cost between -1.04 (commanded valve) and +0.06 (one zone) against main, hot water up to 4.0 kW moved by a quarter.
   Uncapped closed loop, minutes under 45 °C, main to here: 8/0 12 to 25, 8/3 44 to 24, 8/8 72 to 21, 14/0 138 to 25, 14/3 142 to 23, 14/8 97 to 29. Better in five of six.
4. **Update from v12.0.0.** No stored field is added or changed; the solve times are kept in memory only. A new coordinator starts with none, so its first slow plan is as on main (first charge 35 min after the request on both), and the next one knows the time. Checked with a fresh coordinator, not by loading a v12.0.0 store file.
5. **Tests.** 16 mutants of the reviewer's: 15 turn `guard_pins.py` or the new section red, 1 survives (B3). The new section was run on its own, with the file's imports. `structure.py` passes, no budget raised. Goldens: 57 scenarios, no unclaimed drift, no stale fixture; nothing claimed. VERSION, manifest and notes untouched. Scoped gate and mutation table: see the end.
6. **Merges.** Clean with main e834e0ea32, and with emitter-jump d8fcffddf1, buffer-rate c8dd8a797c and setpoint-climb e88fae268b. Conflict with floor-reason f029615635 in `tests/features_plan.py` only: both append a section at the same place, keep both. Floor-reason merges cleanly with the other three and should go first, since this one goes back. The kept-both result was not run.
7. **BODY.md** names this head, closes the issue with `Closes #5065` and holds no detail of an installation. The main fuse sentence is wrong (B2).

## Notes

- Note: behaviour: in an uncapped house asked at the quarter's start with 8-minute solves, the tank is under 45 °C for 25 minutes against 12 on main, because a quarter with 7 minutes left is given up. The body's own table shows 20 against 19 there.
  Carry: #5065
- Note: behaviour: what-if solves are built without the hold while the plan they are compared with has it, so on a slow machine a what-if's cost difference contains the hold itself. Read in the code, size in a what-if not measured.
  Carry: #5065
- Note: tests: two of the ten new checks, "none timed yet" and "the tank a plan starts from is the one measured", were turned red by none of the 16 mutants.
  Carry: #5065
- Note: merge-order: the `tests/features_plan.py` conflict with the floor-reason branch.
  Carry: #5066

## Gate and mutation table

- Scoped gate against the merge base: `MODE: SCOPED -- 41 script(s) run, 4 scoped out`. 40 pass, `tests/entities.py` and `tests/stress.py` included. 1 fails: `tests/typing_ruler.py`, "errors did not grow, recorded 0, measured 29". The merge base measures the same 29 in this box, so the commit does not add to the count; whether the lines are the same was not compared. BODY.md says this too; CI has to confirm it.
- `tests/mutation_table.py --scope changed --max 0`: passes, with an empty pool. Every site of the change is pinned already, so it ran no mutant; the evidence for the tests is the reviewer's own 16 (point 5). B3 is a wrong argument in a call, a kind this table did not draw.
- The red history of the commits was not read here.
