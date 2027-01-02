Design review: revise 6f20c0ac05e157769dc6158b231d866d328569d4
Basis: the note's prototype run by this seat, 21 °C start, cold and moderate day, 8 to 12 houses a case; rows and scripts in `runs/`. Commits 1, 3 and 4 may be built as drawn; commit 2 may not.
**Blocking (`class-open`)**
1. Commit 2, design.md "Night, away and holiday steps keep theirs", is untrue for away. With no return inside the plan `away_until` is None and the setback sits in `comfort_temp_day` itself (`away.py` `_setback_fields`), so `_band_targets` counts the band from 21: 5 K, not 1. Homes at the default 21 °C: 40 of 40 away plans differ, rooms by day +0.28 K in the mean (up to +0.6 from a 21 °C start; the null is at most 0.15). No row of the note runs away. Fix wanted: point 2's, and an away case without a return in the failing tests.
   Carry: R13-SEAM-OBJECTIVE
2. Under 21 the same line widens the band, so a lower wish pulls less. A weekend day of 19.5: rooms 0.10 K warmer than today, over 0.05 K in 10 of 16 cells and never cooler by that much. Simpler, with no day-step test and no exception: `np.minimum(comfort_targets, DEFAULT_COMFORT_TEMP_DAY)` in place of `_band_targets`. Run here: at 22 the same plans as commit 2 to the bit in 16 of 16 cells (+0.26 K, +2.9 %); away, 20 °C and 21 °C plan as today to the bit (14, 16 and 14 cells). Its price: at 20 °C today's fault stays (8 of 68 of the note's cells warmer than at 21, by 0.06 to 0.14 K). If the note keeps the two-sided form, it has to show 19.5 and away, and say why.
   Carry: R13-SEAM-OBJECTIVE
**Held**
3. The rest of commit 2's null: floor 17, 20 and 20.5, weekend, holiday at 18, economy, away with a return in 14 h: the same plans to the bit in all 112 cells.
   Carry: dismissed: confirms the note
4. Commit 4 on a flat day is 0.00 in 16 further kinds (emitters, 90 and 1000 l, read valve, 1.5 kW pump, gas on a small pump), also at a part-load derate of 0.3. It follows from the formula: one price for every hour. So that test guards the code, not the valuation.
   Carry: dismissed: confirms the note
5. Commit 4 may ship with its rest on hourly prices: over those 16 kinds on the cold day the sum off 0 falls from 98 to 34 SEK, at derate 0.3 from 205 to 62. Most of that is the four kinds with an undersized pump; the other 12 go from 36 to 28, and at the derate from 47 to 56. Pricing the gap at the hours walked would read 0, but yesterday's end is credited at the refill price, so the days would no longer add up (reasoned, not run). Correct the text: on the cold day 9 kinds read further off, not 3 (the two-zone houses without a valve too); in spring it overstates (+2.16, was +1.77); at derate 0.3 the worst is 8.9 SEK (was 5.2 there).
   Carry: R13-SEAM-OBJECTIVE
6. Drops. Peak smoothing: carried, also by house (+4.6 ± 1.5, 5 of 6 dearer). Judge, four plans, one descent: carried by the plan rows. Second descent: 26 pairs on two processors cannot exclude 2 SEK either way on tariff days, so "no gain shown" is all it says; #5086 and #5328 staying open is right. No open issue has a simpler cure inside these commits.
   Carry: dismissed: findings stay open with their numbers
7. Commit 3 also takes a tank that is no store out of `_stored_thermal_energy`, which the per-step `stored_kw_th` reads (`stored_at`) and the ledger books as its stored line: name that reader and its test. Read, not run.
   Carry: R13-SEAM-OBJECTIVE
