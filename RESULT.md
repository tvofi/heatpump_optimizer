Fix review: request-changes 1e42f8dc956bf58cf39e480305227a9adaa75676

R13-HONEST-SAVING, final reading, base main 33fe6194ce. Two blocking findings, each with a tested cure of a few lines (`cure.diff`). The total, the percentage and the sum of the parts are right in every home run.

## Blocking
1. **A house with two floors hides most of its cooler rooms under "Less electricity".** `optimizer.py:901` hands the settlement the lower floor only and `zone_solver.py:534` judges that one alone; zone groups count all.
   House `winter_two_zone_no_dhw`, 30 days, `homes.py two_zone 30`: cooler rooms 61.56, less electricity 506.22. With both floors: 220.03 and 347.75; the saving is 1874.32 in both. So 158 is called "energy not bought for the same warmth" (`docs/dashboard-card.md:620`) and is a cooler upper floor: over 10 days it averages 18.25 against a target of 21. The product's own thermostat stands within 0.3 degrees of target upstairs (`ref.py`), so it is the plan's doing. Behind a valve, 4 days: 15.13 to 33.47; `everything_on`, 4 days: 4.46 to 20.07. main has the one-floor figure as `comfort_sek`; the line and its words are new here. BODY.md does not name it.
   Should: count both floors. Null: one floor is unchanged (`cheap_dear`, 30 days); no golden holds the figure. Carry: R13-HONEST-SAVING
2. **A clock that once reads next month leaves that reading as next month's peak.** `tariff.py:286` gives a month its kept peaks back whenever its name returns. `peaks.py`: in October one reading of 9 kW is dated 20 November, then the clock is right. November is billed 9.0 kW here and 2.0 on main, where its real peak is 2.0. (October is cured: 1.0 on main, 5.0 here.)
   Should: give back only peaks dated up to now. With that the same run bills 5.0 and 2.0, and the group's six peak checks still pass. Carry: R13-HONEST-SAVING

## Notes
- **Warmer rooms read 0 in ten houses: true there**, as each bought less than the thermostat. The line can speak: `warm.py`, one degree warmer, no hot water, reads -54.00. The same house with 2 kWh a day spared on hot water reads 0.00, and "Less electricity" 36 in place of 90. None of my 16 solved homes made it speak. The docs state the rule. Carry: dismissed: documented bound, and the total is right
- Cool and sun-warmed hours cancel within a month before the line is made: `spring_sun_cold_nights` +42.53 and -25.08 show 17.45, and the other 25 stand in "Less electricity". Carry: R13-SAVING-HOUSE
- The total's own faults (sun counted as saved, the heat-up after a cooler night, the open month's stored heat) are on main and named in the body. Carry: R13-SAVING-HOUSE
- **`cost_per_month` in the two goldens is not what the canonical machine will record.** The product multiplies the unrounded day (`dhw_learning.py`), the fixture the rounded one: up to 0.15 apart. Here a day of 3.29 gives 100.10, not 100.02. The claims cover it until a whole record. Carry: dismissed: claimed, replaced by the canonical record
- main conflicts in `tests/features_surface.py` only. Keep both sections. Carry: dismissed: for the join, already named by the builder

## By hand
14 homes of 30 days: cheap and dear hours, flat price, two with negative prices, sun, sun with cold nights, peak tariff, away, warming up, stove, slow slab, wide band, two with two floors. Solar and valve for 4 days. Every line worked out from raw kWh and prices: at most 0.01 off. The wood house did not finish in my time limit; its sum is covered by the group's 200 drawn months.

## Words
Six languages read against the English: each line says the same, and a part below zero has its own word. I find no wrong one. On the card "Less electricity" is right once finding 1 is cured. D6 s8 counts 4499 of 4500, confirmed. The next sentence should replace "That is a low-side check, not a validation of the figure ..." (`dashboard-card.md`): it now follows the sentence on updates and no longer points at the check it means.

## Proof
- Finders' scripts, main to head: fee error 0.15 to 0; peak lost 6.0 to 0 kW; receipt short 800 to 0. Their nulls hold.
- Ten mutants of my own in ledger, tariff and coordinator: all red on a named check. None for the month length or the card.
- Null: groups, groups behind a valve, combi, two tanks with wood, slab without water, two floors with a peak tariff, and the six golden configurations: published and stored data equal main's but for `cost_per_month` and `closed_days`. Commands by reading: no solver file changes. The product has no cooling. Builder's harness: 50 houses, gap 0.0, 0 moved.
- `features_surface` and `features_cycle` pass whole. `features_plan`, `features_model` and `card.mjs` showed no failure but hit my time limit, so no verdict from them here. I looked at two of the builder's pictures and took none.

Docs: parts of the saving, month of 30.4 days, window end, advice per month | saving, cooler, warmer, 30 days, window | `dashboard-card.md:620`, finding 1
Home: new behaviour (a table of parts on the Savings page, advice per month 1.3 % higher, peaks kept through a wrong clock), beside three repairs.
Decided in the owner's place: nothing.
