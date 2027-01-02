INCOMPLETE
# R13-HOT-WATER-STEP, second reading, from the home's side

Run at head `f7668c0a8009` against the group's base `939b6b887c7`. The head moved to `cd167986da` at 01:37Z: I read its changed production lines (loops written as ranges) and found no change in what they decide.
Nothing was sent to the builder. My runs are single plans, one run each, and one direct run of the step ledger. The hour-by-hour walk of eight homes is not done.

## Findings, heaviest first

1. **Measured, cause not traced: in the golden house with two zones and a capacity tariff the whole plan gets worse.** `tariff_plus_two_zone`, base then head: bill 72.86 then 76.15 (4.5 % more), score 84.57 then 85.00 (lower is better), pump starts 3 then 4.
   - Its hot water alone gets cheaper, 9.18 then 8.75. The rooms end warmer: degree-hours under the target 56.14 then 53.06, comfort part of the score 11.71 then 8.85.
   - Should: a cheaper hot-water plan leaves the whole plan no worse. Room heat is planned around the hot water, so its search probably ends elsewhere; I did not follow it.
   - The golden claims I read speak of the hot water's cost only. Not read: whether this house is claimed.
2. **Proven on the ledger: a hot-water boost that heats nothing is now shown as *delivered*.**
   - Who: a home with a power meter and a readable mode that boosts hot water in steps the plan left idle, while the pump runs in hot water and the tank stays flat (a stuck valve, for example).
   - Line: `duty_ledger.py:145-158`. The planned rise comes from the plan's own tank curve. The boost is not in the plan, so the curve is flat or falling, and the row is booked by what the pump says it did.
   - Should: *no-rise*, as the base says, and `origin/main` too (`duty_ledger.py` and `boost.py` are the same in both). Four boosted steps on a flat tank through `duty_ledger.observe`: base four times `no-rise`, head four times `delivered`.
   - The same holds for a charge carried into an idle step (`duty_switch.py:802-806`, handed in at `coordinator.py:3249`): base `no-rise`, head `delivered`.
   - Weight: only the Pump Duty Step sensor shows the verdict; no control reads it. A way out: use the curve only where the plan itself books hot water in that step. Read, not run: that a boost makes the step's duty hot water (`pump_arbiter.py:1314-1324`) and that no solve is told of it.
3. **Measured: with the default start price the last pass splits long charges into short ones.** Pump starts in the plan, base then head: summer with hot water only 7 then 9, negative prices 8 then 11, mild with wind and rain 7 then 8.
   - Who: a home at the default price of a start, 0.0 (`const.py:683`). `run_cost` weighs a start only by that price. The golden house that prices starts does not move.
   - In summer the last charge of 7 steps becomes 2 + 1 + 1. The plans cost 0.24, 0.17 and 0.62 less, and the 48-hour house goes the other way, 15 then 11. The docs say the price is what discourages such plans, so this is a choice and not a broken rule.
4. **Measured: behind a low outlet limit the last pass pays more for a small gain.** Layered store, limit 46 degrees. 200 l, 2 degrees outside: hot water costs 9.42 then 9.66, the weighed miss falls by 0.5 %. 300 l, -4 degrees outside: 8.92 then 9.28, the weighed miss falls by 2.1 %, steps 28 then 32, and those begun within 0.3 K of the limit 1 then 5.
   - The pass puts a missed kelvin far above money, so this is as built.
5. **Measured: with one zone and a capacity tariff the rooms end a little colder.** Degree-hours of the coldest room under the comfort minimum 0.029 then 0.248, under the target 44.98 then 47.46; with the 15-minute tariff 0.025 then 0.233 and 45.99 then 48.20.
   - The bill falls by 2.15 and 2.45 and the score by 0.87 and 1.40, so the solver's own weighing prefers it.
6. **Read, not run: a restart while a step's verdict waits leaves it at `no-rise`.** `arbiter_record.py:349` stores the row without the time it waits until. Who: a home restarted within 15 minutes after a hot-water step whose tank warms late. `tests/block_duty.py` pins it, and the base books every such step so, so it is no worse than before.
7. **Unsettled, read: a missed kelvin counts the same at every hour.** `settle` compares the sum over all steps, so in a home that cannot meet its need a miss could move into the shower hours. No home shown.

## The roster's issues and carries

Issues, read in code and tests. I re-ran none; the first reviewer ran the head's tests on the base's code, and 19 checks fail there, as they should.
- 5115: the outlet limit sits in the one charge function, which the published walk and the objective's walk both use.
- 5327, 5330, 5333: the last pass drops, moves and adds single charges; the `_st_` rows of `tests/features_dhw.py` read the shipped plan.
- 5437: a refused weak slot is walked in chunks, not to the horizon's end; two checks in the same file hold the count and the decisions.

Carries, by their place in the roster's list, counted from 0.
- Closed here by the design: 1, 3, 8, 21, 23. Seen in the code: 3 (`hold_steps` is gone), 8 (the last pass), 21 (the set-point rounded up). 1 is not checked.
- Handed on by the design but **not found in the receiving group of the roster** at 01:26Z: 5, 6, 9, 13, 14, 17 (R13-SEAM-OBJECTIVE), 15, 16 (R13-SEAM-SOLVE-RECORD), 10, 25 (R13-SEAM-READINGS). Only 12 is there.
  I searched for a phrase of each, so a reworded one would be missed. 25 also stands in R13-INTAKE-R12-RESIDUE; the other nine have no second holder in round 13.
- Unbuilt, and in need of a row of their own by the design: 0, 2, 4, 11, 18, 19, 22, 24. Not checked: 7 (shortfall at a derate), 20 (not this group's, by the design).

## Sibling places

- `dhw_planner.py:655`, `1287`, `1730` and `1943` still size or walk a charge with `dhw_heat_kw`, without the outlet limit; design section 6 leaves them. For a combi store the ceiling carries the limit. For a tank of its own it does not (`thermal_model.py:943-956`), so there the planners count on a tank the pump cannot reach. In four such plans (set-point 50, limit 50 and 46) the head costs the same or less than the base.

## Followed and found right

- Room heat beside hot water: nine drawn homes, planned with and without the last pass. The score is lower in four and equal in five; adding the price of displaced room heat to the pass changes none. In one home the hot-water cost falls by 0.76 while the whole bill stays the same, so that figure alone overstates the gain.
- Fifteen golden houses: the bill is lower in eleven (0.17 to 2.45), the same in three, higher in one (finding 1). The highest power is unchanged in all, and hot water is short in one, by the same amount as before. The slowest solve goes from 4.2 to 5.2 s.
- A slow computer: the pass takes 1.2 to 3.3 % of a solve's counted work in three homes.
- By reading: the pass never uses held or forced-off steps; a tank sensor lost during the wait never leaves `no-rise`; rows join the log in order; all callers of the written set-point share one function, and a person's own limit is not raised.

Left: the cause of finding 1; the eight homes hour by hour (restart, missing sensor, a person's own change, first day after v12.0.0); solar surplus through the last pass; finding 7 by a run; the siblings `away.py` (reheat price) and `coordinator.py:7960`; carries 1, 7 and 20.
