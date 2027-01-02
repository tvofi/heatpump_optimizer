INCOMPLETE
# R13-HOT-WATER-STEP, second reading, from the home's side

Read at head `f7668c0a8009` (still the newest at 01:28Z) against the group's base `939b6b887c7`; stopped at about 01:30Z.
No blocking fault found, and nothing was sent to the builder. My runs are single plans: the hour-by-hour walk of eight homes is not done.

## Findings, heaviest first

1. **Note, measured: the last pass splits a long hot-water charge into several short ones.** Separate charges in the plan, base then head, in nine golden houses: summer with hot water only 7 then 9 (its last charge of 7 steps becomes 2 + 1 + 1), negative prices 8 then 11 (8 steps become 2 + 1 + 1 + 1), mild with wind and rain 6 then 7. The other six have as many, or one fewer.
   - Who meets it: a home whose compressor starts carry no price. Pump starts in these three plans: 7 then 9, 8 then 11, 7 then 8.
   - Where: `dhw_charges.settle` weighs a start only by its price (`run_cost`), so at zero a split is free.
   - It may be intended: the plans cost 0.24, 0.17 and 0.62 less, and `tests/features_dhw.py` holds that a priced start keeps a charge whole. Not checked: the three houses' start price, and whether the docs say this. The pass is new here; `origin/main` was not run.
2. **Note, measured: in the golden house with a capacity tariff the rooms end colder.** Base then head: `cold` 0.029 then 0.248 and `under-target` 44.98 then 47.46 (columns of my probe, degree-hours), comfort part of the score 31.28 then 32.55.
   - The bill falls from 33.36 to 31.21 and the score from 64.63 to 63.76, so the solver's own weighing prefers it. Not compared with the wording of the golden claim.
   - In seven of the other eight houses the rooms do not move. In the 48-hour house `under-target` goes from 89.05 to 91.29 with the comfort part unchanged.
3. **Note, read, not run: a restart while a step's verdict waits leaves it at `no-rise`.** Who: a home restarted within 15 minutes after a hot-water step whose tank warms late.
   - `arbiter_record.py:349` stores the waiting row with its provisional verdict but not the time it waits until, and the load puts it in the log. A charge that worked stays booked as one that warmed nothing.
   - `tests/block_duty.py` pins this. The base books every such step `no-rise` at once, so it is no worse than before.
4. **Unsettled, read: a charge carried into a step the plan left idle would be booked `delivered` although the tank stays flat.** `duty_switch.py:802-806` copies the plan with hot water on for the step and keeps the plan's tank curve; `duty_ledger.py:145-158` reads the planned rise from that curve and finds none. The base says `no-rise`.
   - It needs the carry to last to the step's end. Not followed: that the arbiter's inputs hold this copy (the docstring says so), and what a boost does.
5. **Unsettled, read: a missed kelvin counts the same at every hour.** `settle` compares the sum of missed kelvin over all steps, so in a home that cannot meet its need a miss could move into the shower hours. No home shown; the design review counted no step more than 0.5 K worse in 456 plans.
6. **Unsettled, read: sibling places without the outlet limit.** `dhw_planner.py:655`, `1287`, `1730` and `1943` turn power into tank heat with `dhw_heat_kw`, not with the new bounded `dhw_charge_kw`. Design section 6 leaves the planners so, because the finished plan is judged on the bounded walk.
   - Line 1730 is the capacity clamp's own walk. Its comment says it "cannot disagree with the trajectory it is protecting"; past the outlet limit it could. Not followed: whether the ceiling already keeps it below that limit.

## The roster's issues and carries at this head

Issues, read in code and tests. I re-ran none; the first reviewer ran the head's tests on the base's code, and 19 checks fail there, as they should.
- 5115: the outlet limit sits in the one charge function, which the published walk and the objective's walk both use.
- 5327, 5330, 5333: the last pass drops, moves and adds single charges; the `_st_` rows of `tests/features_dhw.py` read the shipped plan.
- 5437: a refused weak slot is walked in chunks, not to the horizon's end; two checks in the same file hold the count and the decisions.

Carries, by their place in the roster's list, counted from 0.
- Closed here by the design: 1, 3, 8, 21, 23. Seen in the code: 3 (`hold_steps` is gone), 8 (the last pass), 21 (the set-point rounded up). 1 is not checked.
- Handed on by the design but **not found in the receiving group of the roster** at 01:26Z: 5, 6, 9, 13, 14, 17 (R13-SEAM-OBJECTIVE), 15, 16 (R13-SEAM-SOLVE-RECORD), 10, 25 (R13-SEAM-READINGS). Only 12 is there.
  I searched for a phrase of each, so a reworded one would be missed. 25 also stands in R13-INTAKE-R12-RESIDUE; the other nine have no second holder in round 13.
- Unbuilt, and in need of a row of their own by the design: 0, 2, 4, 11, 18, 19, 22, 24.
- Not checked: 7 (shortfall at a derate) and 20 (not this group's, by the design).

## Followed and found right

- Room heat beside hot water: nine drawn homes (own tank or layered store, pump of 2.0 or 2.5 kW, 2 or -4 degrees outside), planned with and without the last pass. The score is lower in four and equal in five. Adding the price of displaced room heat to the pass changes no score. In one home the hot-water cost falls by 0.76 while the whole bill stays the same, so that figure alone overstates the gain.
- Nine golden houses: the bill is lower in all (0.17 to 2.15), the highest power is unchanged, and hot water falls short in none. The slowest solve goes from 1.8 to 2.2 s.
- A slow computer: the pass takes 1.2 to 3.3 % of a solve's counted work in three homes (own tank; own tank starting at 15 degrees on a 2 kW pump; mixed store at a 45 degree limit).
- By reading: the pass never uses held or forced-off steps; a tank sensor lost during the wait never leaves `no-rise`; rows join the log in order; all callers of the written set-point share one function, and a person's own limit is not raised; days of 23 and 25 hours follow the same clock in both walks.

Left: the eight homes hour by hour (restart, missing sensor, a person's own change, first day after v12.0.0); a capacity tariff and solar surplus through the last pass; findings 4 to 6 by a run; the siblings `away.py` (reheat price) and `coordinator.py:7960`; carries 1, 7 and 20.
