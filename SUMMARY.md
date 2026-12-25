# A3 learners: special cases added from v11.0.0 to v11.1.0

Range 8178ae9f36 to 638ef80fdb. Files: sysid, issued_forecasts, fabric_learning, quiet_windows, ledger, dhw_charges, draw_range, accuracy, pv. dhw_draws did not change. duty_ledger changed (16 lines) but is not in the A3 row, so it is not examined here.

## Result

Five additions and four small ledger branches do not earn their place and can go. The new ceiling check should give way to one simpler rule that measures better. Most of the rest is sound.

Census: 364 items (77 functions, 6 classes, 36 constants, 27 fields, 20 parameters, 198 conditions). Examined: 364. Command, from the repository: `bash census.sh > census.tsv`.

| verdict | items |
|---|---|
| KEEP | 290 |
| MERGE | 42 |
| REMOVE | 17 |
| UNPROVEN | 15 |

table.tsv has one row per item. Verdict, reason and numbers were reached per group and copied to each of its items. 19 of the 34 KEEP groups rest on reading the source or the commit, not on a take-out; their evidence column says so.

## The heaviest, measured

Both arms ran on one machine. "Out" means the item was removed.

| item | verdict | with it | out | null |
|---|---|---|---|---|
| Ceiling check `ceiling_contradicted` | MERGE | top learned over 10 % low: 1.4 % of stores; mean band error 11.9 % | 38.9 %; 9.3 % | up to 9 points per cell, 1.2 on average |
| One rule in its place: the second-largest sample | proposed | 1.1 %; 1.7 % | | under 0.4 points |
| Told-COP term, 0.010 | REMOVE | fits over 10 % wrong: 26 of 512; mean error after adoption 9.46 % | 27; 9.21 % | wide, see limits |
| Told-outdoor term, 0.15 K | REMOVE | 26; 9.46 % | 26; 9.35 % | same |
| Unmetered weight cap, 0.5 | REMOVE | 26; 9.46 % | 26; 9.46 % (bound 2 rows of 512) | same |
| COP column cache, weak-keyed and pickled | REMOVE | solve 345 to 430 ms | -0.8 to +13 ms | -24 to +17 ms |
| `time.sleep(0)` every 8 steps | REMOVE | longest thread wait 12.00 ms | 12.01 ms | 12.05 ms |
| Drift term `_slab_drift_bias_halfwidth` | KEEP | 26 fits over 10 % wrong; worst at -0.02 K/h 6 % | 47; 51 % | wide, see limits |
| Joint heat-loss and gains fit | KEEP | day 60: scale error 0.5 %, gains error 0.042 kW | 9.0 %; 0.245 kW | 0.4 to 2.7 %; 0.007 to 0.029 kW |
| Its lagged instrument | KEEP | 0.1 K noise, day 60: scale error 1.6 % | 7.9 % (18 of 18 cells) | 1.2 to 4.7 % |
| Older folds kept beside the joint fit | KEEP | day 7 room error 0.069 K | 0.284 K | not computed at day 7 |
| Experiment interval | KEEP | sweep at 60 min: 5 levels | 3 levels; the fit fails at 90 and 120 min | runs repeat exactly |
| Space draw beside a hot-water charge | KEEP | derate 0.2: at most 0.2 degree-hours missed | up to 6.8 | derate 0: same bytes |
| Run level raised to the pump's minimum | KEEP | 3.0 kW on 3.5 kW: 0.115 degree-hours missed | 0.331, and 5.4 % dearer | low-minimum pumps: same bytes |

The drift term has a price. It also refuses 65 fits that were within 10 %, and the mean error after adoption is worse with it (9.46 against 8.74 %). It stays because it stops fits up to 51 % wrong.

## Proposed removals and merges, by fixer

**R1, sysid gate** (REMOVE, 9 items): `COP_PRIOR_LOG_SD`, `OUTDOOR_BIAS_PRIOR_SD_K`, `UNMETERED_WEIGHT_CAP`, `heat_metered`, and the two extra arguments of `told`, which return to the slab pair. The take-out is exact/takeout.diff.

**R2, hot-water program** (REMOVE, 4 items): `_COP_COLUMNS`, `_cop_column` and the `sleep(0)`. Run it on a Raspberry Pi first: these were speed measures and only this machine was timed.

**R3, ledger** (REMOVE, 4 items): the `if share else` form, the all-equal return in `_mean_of`, the one-part rewrite in `interval_parts`, and the no-surplus return in `priced`. The first changes no bit in 7861 values; the others change at most 1.2e-15.

**M1, ceiling store** (MERGE): learn the second-largest sample. It replaces the median, `ceiling_contradicted` and, after a check, `_overdrawn`. With 2 % meter spikes of 1.4 times it still leads: 3.5 % mean band error against 13.3 %.

**M2, one longest-cycle rule** (MERGE): `PAIR_MAX_H`, `longest_sample_hours` and the two cooling limits ask one question with four constants.

**M3, one stamp-age rule** (MERGE): the "ahead of the clock counts as none" test stands in three places; `drift.stored_age_seconds` can own it.

**M4, sysid plant** (MERGE): `seed_from_plant` repeats `HousePlant.of_params`, with the same numbers in both layouts. Making `pump` required drops two branches that only a default argument and the tests use.

**M5, issued forecasts** (MERGE): encoding checks what decoding checks again. Encode once, then run the reader's validator. `horizon_summary` can then read decoded rows. 20 branches.

**M6, fuel marks** (MERGE): stop writing the two older fuel marks; the new one is on every month from now on.

R1, R2 and the first item of R3 together: 3 files, 60 lines out, 10 in, 6 of the counted branches gone. The other three of R3 are 3 branches more. The merges cover 34 counted branches; how many go depends on the fix.
Architecture score of that take-out: dS +0.0000 NULL (no counted metric moves).

## Tests on the take-out (R1 and the first item of R3)

- guard_pins: 656 passed in both arms.
- features_model: 666 checks passed without the take-out. With it, the #4564 check fails and the script then stops at the adoption check that passes `heat_metered`. Both pin the removed terms. The checks after that stop did not run.
- R2 was not run through its tests; features_plan and features_surface name `_cop_column`.

## Controls

- Five items believed sound pass the bar on measurement: the experiment interval, the joint fit, its lagged instrument, the space draw beside a charge, and the run level at the pump's minimum.
- A planted needless branch (a 60-minute case in `longest_sample_hours`) is found by the census as its one item, changes 0 of 24 values, and comes out as REMOVE.

## UNPROVEN, not measured

For each: remove it in a scratch tree, then run `PYTHONPATH=tests/hastub python3 tests/features_model.py` in both trees and the rows named here.

1. Night-hours limit for the probe (`_begin_bounded`, `_sweep_start_refusal`): drive a probe armed one hour before the cheap hours end, with `python3 draw/h2.py <tree> <out> 5` as the driver; compare dear hours at full power.
2. Silent cap under an on/off pump's level (`compose`): plan an on/off install with a silent row, `PYTHONPATH=tests/hastub python3 tests/features_plan.py`; compare degree-hours missed.
3. Hold power from the plant's balance (`_held_equilibrium`): `python3 sysid/harness.py run . <out> {0,1} 2 5 30,5` with the old two-rollout estimate as an arm; compare nights refused at the arm.
4. Re-seeding a waiting experiment (`follow_plant`): restart with a learned scale of 1.3, same driver; compare the fitted heat loss.
5. Forecast listener registry (`listen`, `listener_for`): no user effect to measure; compare `tools/audit/archscore/score.py --diff` with a direct call.

## Also seen

A defect in the new joint fit, for installs with internal-gains learning on and gains that peak in the evening. Hours never sampled in the dark climb to the ceiling: 0.9 kW learned against a true 0.2 kW at day 60. `fold_joint_heat_loss_and_gains` averages the gains before clipping them, while the sampled hours are clipped, so the difference is added again at every step. Averaging the clipped gains cuts the one-day room error at day 60 from 0.187 to 0.042 K (18 of 18 cells, null 0.009 to 0.012). Evidence: fabric/report_fg.txt, arms A and F.

## Limits

- Helper agents wrote and ran the sysid, draw, fabric and hot-water harnesses to this seat's design. This seat read their reports, not every log line.
- sysid: 8 derived one-zone houses, one plant model, true COP 3, 0 degC outdoors. Two-zone was not run. The noise cases share their draws between houses, so 5 seeds is the real sample, and admissions per seed ranged from 0 to 6 of 8.
- fabric: one weather family, 3 seeds, no two-zone, no plant mismatch. Gains learning is off by default.
- Ceiling store: simulated samples, with draws held by the load uniform between 45 and 90 % of the top. The replacement rule was not run through a solve or on field data. The table's error for the check (11.9 %) and for its replacement come from the same script, h1q.py; the 1.4 and 38.9 % come from h1.py, which reads 0.9 and 36.8 % in h1q.py.
- Hot-water timing: a shared 4-core machine; one row overlapped other tests. The thread wait was measured on 2 rows.
- The space-draw rows re-simulate the plan with the same model that planned it.
