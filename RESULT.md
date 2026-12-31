Fix review: blocked 65651c194eadc1d09f5065b6805948343584cf72 class-open: a uniform combi store (dhw_charge_below 0.7) still returns lukewarm, the reheat estimate leaves the share out

# review-r13-tank-recovery, round 1

Reviewed: 65651c194eadc1d09f5065b6805948343584cf72 on base main 9fdad610b6. Harness: the reviewer's own (`harness/house.py`, `cases.py`, `est.py`, `mut.py`); it borrows only the options-flow rig of the row 1 probe (`rig.py`). The finder's harness was run too: 30.89 C at the return on main, 48.85 with the repair (1.5 kW, 300 l); 39.86 and 54.31 (2 kW, 200 l).

The repair works for a separate tank, a wood tank with coil, two zones, zone groups, and a combi store that warms only its hot-water part. It does not repair a combi store of the kind `uniform`.

## Blocking

1. **The reheat estimate leaves out the part of a charge that warms the heating part of a combi store.** `away.tank_recovery_hours` turns the missing heat into power with `power_for_heat_kw`, which knows nothing of `dhw_charge_below`. The model's own charge (`dhw_heat_kw`) puts only `1 - dhw_charge_below` of the heat into the hot-water part, and its inverse (`dhw_added_power_kw`) divides by that share. The options flow stores 0.7 for every store answered as `uniform` (`config_flow._combi_store_finish`), so the reheat starts far too late there.
   - Estimate against the tank model stepped at full power, 2 kW and 200 l, share 0.7: 1.21 h against 3.15 h at 15 C outside; 2.17 against 6.40 at -10 C.
   - Failing case, closed loop (`uniform_flow`): the store needs 51.2 C and stands at 40.5 at the return (main 32.3). 4 kW (`uniform_flow_big_pump`): 47.7. 3 kW at 0 C outside (`uniform_flow_out0`): 40.8.
   - Cause proven: with the heat divided by `1 - dhw_charge_below` and nothing else changed, the same three houses stand at 52.8, 55.9 and 54.2 C.
   - No check in the suite covers a combi store here: a mutant that drops the exchanger (`store_temp_for_tap`) survives as well. A check of the estimate for a `uniform` store with share 0.7 against the stepped tank would catch both.
   - It is better than main in every one of these houses; it blocks because the fault the commit names stays in a kind of store the program offers.
   Carry: #4749

## Notes, not blocking

2. **The start signal has no memory.** When the tank warms faster than estimated, `dhw_recovery_active` drops, the plan falls back to the away minimum, the charge stops half way and starts again an update later. 1 kW and 500 l: 5 switchings and 4 starts of the hot water over the run (main 1). At 15-minute updates: 7 and 4 (main 1). The tank was above its minimum at the return in every such case, so nobody meets cold water; the price is extra starts. Holding the signal until the return, while the stated return is unchanged, gave 1 switching in all five cases tried and 1 to 3 starts. Worth taking with the fix of point 1.
   Carry: #4749
3. **Dear hours.** The reheat starts at a fixed distance from the return and does not look for cheap hours before it. With the price six times higher from 4 h to 1 h before the return (`dear`, 1.5 kW and 300 l) it buys 1.8 kWh there, and the run costs 6.23 against 1.65. The heat is needed: main stands at 36.2 C. With a strong pump (`dear_strong`) nothing is bought in the dear hours. Buying it earlier belongs to the plan's general "reach this by then" of row 2.
   Carry: dismissed: needed heat, and row 2 of the prework already holds the general rule
4. **A quiet window over the reheat.** With hot water off from 13 to 16 and a return at 17 the result is main's, 36.2 C. The window is respected; the estimate does not start ahead of it.
   Carry: dismissed: no worse than main and the window is the user's own
5. **The limit of 24 h has no check.** The mutant that removes it survives. It matters only for a pump that needs more than a day.
   Carry: dismissed: very small reach
6. **Text.** `docs/how-it-works.md`, "Away and holiday mode": "The plan expects no hot-water draws while away; they count again once recovery starts" now needs the tank's own start. The new signal is in no sensor, so a user sees the tank heating while `recovery_active` reads off.
   Carry: #4749

## The questions of the brief

1. Reproduced and repaired, except as in point 1. A return stated half an hour ahead: identical to main; one and a half hours ahead: 42.9 C against 36.4. A stated return that has passed while the calendar still says away (`ret_past`): the reheat came in time (53.1 against 36.3) and the tank stays held afterwards as on main, with 4 starts against 2. A return beyond the plan, or none stated: nothing starts early. A return moved closer 2 h before: 48.3 C against 36.2. A return moved later: 50.4 against 36.2. A tank already warm, no hot water, nobody away: the same as main.
2. Rooms on a cold day: where the rooms' own recovery is longer the runs are identical. Where the house is warm and it is cold outside (`cold_warm_room`), the room is 0.05 K lower at the return and the tank 17.8 K warmer. Hygiene heating due: identical. A manual hold of hot water is respected to its end. The cost follows the added heat; the most is point 3.
3. **The live kind of combi store.** Its settings were not read here; a layered store with little capacity was taken for it (120 to 135 l of hot-water part, 2 to 3 kW, share 0 and 0.3). It never stands colder at the return than on main: 55.9 and 55.9, 54.7 and 54.7, and 55.9 against 48.5 with a warm house on a cold day. Starts are at most one more.
4. The author's exact mutants are not published, so eight were rebuilt from the report. All eight fail at least one named check. Two of my three own survive, points 1 and 5; the third fails. The killed mutants ran `tests/features.py` up to the end of the new checks (line 4958) with a clean null of 401 checks. The two survivors: the whole file was run on each beside an unchanged null, and all three give the same one failure of 6440, "_bootstrap drops the package directory so datetime is stdlib", which concerns import paths and no line of this patch. So both survive the whole file. That failure was not traced, nor run on main; the author reports the file as passing.
5. Main is at 3080188d92 now. Patch, main and #5045 (d0384df20d) merge without a conflict; #5045 touches neither file of the patch. On the joined tree: the new checks (401 up to line 4958 of `tests/features.py`), `structure.py`, `env_drift.py --all origin/main`, `doc_claims.py` (493), `features_dhw.py` (217) and `guard_pins.py` (1204) all pass. Claim files, `VERSION`, manifest and notes are untouched and no budget is raised.

## Every house

Closed loop: real options flow, real coordinator, real solve every 30 minutes (`q15`: 15). The tank and rooms follow the plan's own trajectory, so nothing here measures the model against a real house; `slow_real`, `fast_real`, `very_fast` and `min_power` scale the tank's rise by 0.75, 1.3, 1.3 and 1.2. The case names are defined in `harness/cases.py`. "Switchings" counts changes of the new signal before the return; one is the normal start.

| Case | Needs | Tank at return, main | with the repair | Room at return, main / repair | Cost, main / repair | Starts, main / repair | Switchings |
|---|---|---|---|---|---|---|---|
| sep_weak | 45.0 | 36.2 | 53.1 | 21.74 / 21.74 | 3.59 / 3.85 | 2 / 2 | 1 |
| sep_mid | 45.0 | 55.0 | 55.0 | 21.74 / 21.74 | 2.76 / 2.75 | 2 / 3 | 1 |
| sep_strong | 45.0 | 55.0 | 55.0 | 21.74 / 21.74 | 2.58 / 2.58 | 3 / 3 | 1 |
| sep_1kw_500 | 45.0 | 28.9 | 47.5 | 21.45 / 21.45 | 3.15 / 4.21 | 1 / 4 | 5 |
| present | 45.0 | 54.2 | 54.2 | 21.74 / 21.74 | 1.62 / 1.62 | 6 / 6 | 0 |
| warm_tank | 45.0 | 55.0 | 55.0 | 21.74 / 21.74 | 1.65 / 1.65 | 2 / 2 | 1 |
| no_dhw | None | 22.0 | 22.0 | 21.74 / 21.74 | 0.0 / 0.0 | 0 / 0 | 1 |
| slow_real | 45.0 | 32.6 | 46.7 | 21.74 / 21.74 | 4.04 / 4.28 | 2 / 3 | 1 |
| fast_real | 45.0 | 40.5 | 54.3 | 21.74 / 21.74 | 2.96 / 3.13 | 2 / 3 | 3 |
| cold_day | 45.0 | 55.0 | 55.0 | 15.42 / 15.42 | 27.13 / 27.13 | 6 / 6 | 1 |
| cold_day_weak | 45.0 | 55.0 | 55.0 | 17.5 / 17.5 | 20.38 / 20.38 | 7 / 7 | 1 |
| cool_shared | 45.0 | 55.0 | 55.0 | 19.75 / 19.75 | 4.45 / 4.45 | 4 / 4 | 1 |
| layered_small | 51.2 | 55.9 | 55.9 | 21.76 / 21.76 | 2.27 / 2.24 | 5 / 6 | 1 |
| layered_weak | 51.2 | 45.1 | 55.8 | 21.78 / 21.78 | 3.09 / 3.07 | 3 / 6 | 1 |
| uniform | 51.2 | 50.6 | 55.9 | 21.74 / 21.74 | 3.1 / 3.04 | 4 / 6 | 1 |
| tank_in_tank | 51.2 | 50.6 | 55.9 | 21.74 / 21.74 | 3.1 / 3.04 | 4 / 6 | 1 |
| unasked | 51.2 | 50.6 | 55.9 | 21.78 / 21.78 | 3.08 / 3.03 | 4 / 6 | 1 |
| layered_cold | 51.2 | 54.6 | 54.6 | 17.25 / 17.25 | 25.85 / 25.85 | 10 / 10 | 1 |
| wood_coil | 45.0 | 36.2 | 53.1 | 21.74 / 21.74 | 3.59 / 3.85 | 2 / 2 | 1 |
| two_zone | 45.0 | 36.2 | 53.1 | 21.58 / 21.58 | 3.59 / 3.85 | 2 / 2 | 1 |
| groups | 45.0 | 36.2 | 53.1 | 21.51 / 21.51 | 3.59 / 3.85 | 2 / 2 | 1 |
| ret_past | 45.0 | 36.3 | 53.1 | 21.91 / 21.91 | 3.2 / 3.24 | 2 / 4 | 1 |
| ret_now | 45.0 | 29.2 | 29.2 | 22.0 / 22.0 | 2.52 / 2.52 | 1 / 1 | 0 |
| ret_soon | 45.0 | 36.4 | 42.9 | 21.98 / 21.98 | 2.63 / 2.73 | 2 / 2 | 0 |
| ret_far | 45.0 | 21.9 | 21.9 | 21.91 / 21.91 | 0.0 / 0.0 | 0 / 0 | 0 |
| moved_earlier | 45.0 | 36.2 | 48.3 | 21.74 / 21.74 | 3.59 / 3.47 | 2 / 2 | 1 |
| moved_later | 45.0 | 36.2 | 50.4 | 21.65 / 21.65 | 2.92 / 3.4 | 2 / 4 | 3 |
| no_return | 45.0 | 21.8 | 21.8 | 21.74 / 21.74 | 3.21 / 3.21 | 1 / 1 | 0 |
| dear | 45.0 | 36.2 | 53.1 | 21.74 / 21.74 | 1.65 / 6.23 | 3 / 2 | 1 |
| dear_strong | 45.0 | 55.0 | 55.0 | 21.74 / 21.74 | 1.25 / 1.25 | 5 / 5 | 1 |
| quiet | 45.0 | 36.2 | 36.2 | 21.74 / 21.74 | 3.59 / 3.59 | 2 / 2 | 1 |
| quiet_silent | 45.0 | 40.9 | 54.9 | 21.74 / 21.74 | 3.64 / 3.87 | 3 / 2 | 1 |
| hold | 45.0 | 36.2 | 53.1 | 21.74 / 21.74 | 3.59 / 3.85 | 2 / 2 | 1 |
| hyg_due | 45.0 | 57.9 | 57.9 | 21.74 / 21.74 | 3.56 / 3.56 | 2 / 2 | 1 |
| hyg_due_strong | 45.0 | 56.8 | 56.8 | 21.74 / 21.74 | 2.37 / 2.37 | 2 / 2 | 1 |
| night_return | 45.0 | 21.8 | 40.6 | 21.74 / 21.74 | 0.72 / 2.37 | 1 / 2 | 1 |
| schedule | 45.0 | 36.2 | 53.1 | 21.74 / 21.74 | 3.77 / 3.65 | 3 / 4 | 1 |
| combi_real | 51.2 | 54.7 | 54.7 | 21.78 / 21.78 | 3.37 / 3.37 | 5 / 5 | 1 |
| combi_below_weak | 51.2 | 32.0 | 43.2 | 21.81 / 21.85 | 4.6 / 6.26 | 3 / 3 | 1 |
| uniform_below | 51.2 | 32.0 | 43.2 | 21.77 / 21.81 | 4.6 / 6.26 | 3 / 3 | 1 |
| combi_real_cold | 51.2 | 55.9 | 55.9 | 19.02 / 19.02 | 31.99 / 31.99 | 9 / 9 | 1 |
| combi_real_dear | 51.2 | 55.9 | 55.9 | 21.77 / 21.77 | 1.72 / 1.72 | 3 / 3 | 1 |
| cold_warm_room | 45.0 | 31.9 | 49.7 | 20.88 / 20.83 | 8.53 / 9.92 | 1 / 2 | 1 |
| cold_warm_room_weak | 45.0 | 30.3 | 49.0 | 21.92 / 21.92 | 4.52 / 5.77 | 1 / 3 | 1 |
| cold_warm_combi | 51.2 | 48.5 | 55.9 | 21.47 / 21.48 | 5.5 / 5.45 | 4 / 5 | 1 |
| very_fast | 45.0 | 31.0 | 50.3 | 21.45 / 21.45 | 2.85 / 3.19 | 2 / 5 | 7 |
| tank40 | 45.0 | 49.8 | 49.8 | 21.74 / 21.74 | 2.2 / 2.2 | 2 / 2 | 1 |
| just_warm | 45.0 | 53.6 | 53.6 | 21.74 / 21.74 | 2.17 / 2.17 | 2 / 2 | 1 |
| min_power | 45.0 | 35.6 | 52.1 | 21.55 / 21.55 | 3.1 / 3.28 | 1 / 3 | 3 |
| q15_1kw_500 | 45.0 | 29.0 | 48.9 | 21.79 / 21.79 | 1.42 / 3.88 | 1 / 4 | 7 |
| q15_weak | 45.0 | 36.3 | 53.1 | 21.91 / 21.91 | 1.48 / 2.58 | 1 / 1 | 1 |
| q15_fast | 45.0 | 40.5 | 54.1 | 21.91 / 21.91 | 1.48 / 2.03 | 1 / 3 | 3 |
| q15_combi | 51.2 | 39.9 | 54.7 | 21.82 / 21.82 | 1.81 / 2.73 | 2 / 3 | 1 |
| uniform_flow | 51.2 | 32.3 | 40.5 | 21.75 / 21.78 | 3.58 / 5.14 | 3 / 3 | 1 |
| uniform_flow_big_pump | 51.2 | 40.7 | 47.7 | 21.91 / 21.92 | 5.82 / 7.11 | 3 / 3 | 1 |
| uniform_flow_out0 | 51.2 | 32.3 | 40.8 | 22.07 / 22.14 | 5.1 / 7.34 | 3 / 3 | 1 |

## Not judged

The scoped gate and the full suite were not run here, the author's mutant driver was not available, and cooling was not tried.
