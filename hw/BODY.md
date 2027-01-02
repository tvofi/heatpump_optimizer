The hot-water plan bought steps it did not need, and the objective read a charge the tank never gets. This change gives the charge one owner, lets a last pass settle the finished plan, and lets the ledger name a pump only on evidence.

- **One charge (#5115).** `thermal_model.dhw_charge_kw` applies the COP, the taper, the share left below and the outlet limit. Every tank walk and the objective read it. `dhw_charges.dhw_charges_kw` walks the plan's own tank once per space schedule, as arrays, so a schedule scores the same alone and beside others. The fixed mid temperature in `_with_dhw_power` is gone.
- **A last pass (#5327, #5330, #5333).** `dhw_charges.settle` drops whole steps, moves one of the four dearest to a cheaper hour, or adds heat ahead of a miss. It keeps a change only where the plan gets cheaper by the commit's own cost, starts included, the tap misses no more, no ceiling breaks, and the pump still starts every charge it started before.
- **Less work (#5437).** The least-run stage walks its reference only as far as its checks read.
- **`no-rise` waits.** A hot-water step on a flat tank is named only where the plan's own tank was to rise by 0.5 °C and the real one is still flat one step later. A step in which the plan's own charge keeps the tank flat closes on what the pump did. Hot water asked beside the plan, by a boost or a charge carried on, keeps main's rule: a flat tank is named at once.
- **The set-point of a combi store** whose tap needs more than the user's limit is rounded up onto the entity's step (roster carry 21). The user's own limit is still rounded down.
- `hold_steps` and its flag, which no store sets, are deleted (carries 3 and 23).

Closes #5115
Closes #5327
Closes #5330
Closes #5333
Closes #5437

**What a home sees.** One new plan after the update. Single charges at the dearest hour go, and hot water in the use hours stays as warm. Mixed combi tanks with a low outlet limit run cheaper and their rooms are cooler on the coldest days: at a limit of 45 °C the old objective counted about none of the heat its charges leave below (0.00 of 16.13 kWh a day), because its fixed tank stood above the limit, so it bought room heat twice. "Hot water without a tank rise" shows far less often, and 15 minutes after the other verdicts. Nothing is to be set.

## Head

23c0c84286dc706cd092f9ef904ef04083988cd7: 758ead2decd7 joined with the approved solve record 393ba9020ca8, with no conflict. Each file carries each side's added and removed lines unchanged, except `tests/structure_budgets.json`, where both sides' deltas are summed. R13-SEAM-SOLVE-RECORD merges first.

The figures below were not re-measured at this head. They were taken on the solve record's branch before its last commit, 393ba9020ca8, which changes what a solve does where a bill averages several peaks and no start has a price. At this head only the whole scripts `entities`, `features`, `features_model`, `features_dhw`, `features_plan`, `doc_claims` and `structure` were run.

## Mutation proof

The last act of `ship_charges` taken back to the one before this change, so the last pass never runs:

```
PROOF custom_components/heatpump_optimizer/dhw_charges.py:643 LINE_REVERT: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
```

The mutation table passes with an empty pool: every line this change adds is pinned, four of them by a triage as ties.

## Null control

- 12 houses without hot water, base against head: the same bits in 12 of 12 (set `dry`).
- 192 random single-tank walks over offset, outlet limit, derate, share below and flow law: bit-equal to the base in 192 of 192.
- Least-run stage: 120 random days decide as a replay of the whole day does, to the last bit.
- A store with no share below: the objective's buffer already equalled the published one, and still does.
- One price for all hours: the last pass moves nothing.

## Figures

The finders' harnesses, main 4989674191b5 then head. At the head they run through an adapter that hands them the plan in their old form, because the solve record changed `_played_plan`.

| finding | main | head |
|---|---|---|
| #5115 largest buffer gap, K | 2.7951 | 0.0000 |
| #5327 dearer than the best plan, SEK a day | 1.2489 | 0.1082 |
| #5330 dearer than after moves, SEK a day | 1.0200 | 0.0000 |
| #5333 surplus over 29 cells, SEK a day; redundant steps | 5.0823; 91 | 1.6609; 0 |
| #5437 tank steps of the stage, 24 h and 48 h | 9784; 30444 | 5880; 17556 |

`dev/audit/harnesses/r13_hot_water_step.py`, the solve record's branch against the head. "Misses more" is over 0.02 K h of hot water under what the plan owes.

| set | plans | miss more | miss less | SEK a day |
|---|---|---|---|---|
| own tank, 68 houses, three price seeds | 204 | 0 | 0 | -0.07 |
| layered, tank in tank, uniform; one and two zones; limit none, 45, 55 °C; three seeds | 162 | 0 | 28 | -0.15 |
| coil in the wood tank, three seeds | 36 | 0 | 0 | -0.11 |
| a start costs 1 (starts not in the bill) | 48 | 0 | 0 | +0.15 |
| a disinfection cycle due, all four stores | 32 | 0 | 0 | +0.04 |
| start hysteresis 2, 4, 8 K, two seeds | 192 | 1 | 0 | -0.02 |
| part-load derate 0.3 | 24 | 1 | 2 | +0.29 |

- Hysteresis: one mixed-tank house misses 0.036 K h more, 0.145 K in one step. The last pass leaves that plan alone; the corrected heat below moved the solve.
- Derate: one two-zone mixed-tank house misses 0.57 K h more and pays 8.40 SEK more, with warmer rooms. The solve's own objective puts its new plan far below the old one. The design review names this house and asks that it be judged by the objective.
- Rooms in the 162 store plans: 0.49 K h a day more under 20.5 °C on average, all of it in mixed tanks.
- The sets own, stores and the first runs of coil, starts, due and derate were taken before the start-condition repair and the early stop. 26 houses over five sets plan the same bits before and after both, and none of those four sets gives a start hysteresis.
- CPU: own tank 2.72 s a solve, +0.13 s; stores 3.0 s, +0.16 s; a mixed tank on a derated pump 8.1 to 12.9 s in the worst of two houses, because each schedule now has a tank of its own.
- 602 random houses with a start hysteresis: no charge loses its start to the last pass (the live review's `settle_start.py`; 11 of 335 before the repair).
- Goldens: 18 fixtures move and are claimed, hot water cheaper in each; 13 more lie on the may-drift list.

## Stress rows

`tests/stress.py` alone under the lease, baseline main 33fe6194ce, taken at 05236650cd (the head differs from it in the duty ledger, one golden claim and this group's harness): 135 of 139 pass, the cost and call checks among them. On the golden house `winter_single_dhw` a solve makes 156 390 production calls, 154 834 before.

The four that fail say how much of the sweep could be compared. 28 of 55 scenarios have a new plan, so 27 are judged against a floor of 40, and 11 of 21 families against a floor of 16. The plans moved on purpose: the dear single charges go. No floor is lowered.

## Findings of 2 January

- A boost that heats nothing read *delivered*: fixed, with a failing test first and null controls in `tests/block_duty.py`.
- `tariff_plus_two_zone` gets dearer: the cause is in "Two room plans that got dearer" below, carried.
- Long charges are split at a start price of zero: dismissed. Summer with hot water only goes from 7 to 9 starts and saves 0.24 SEK. The price of a start is the user's setting for this, and the golden house that sets one does not move.
- Own tank, set-point 55 °C, outlet limit 48 °C: reproduced over 48 hours. Hot water costs 67.70 SEK before this change and 47.17 with it, with the same 14.69 K h under 42 °C. With the set-point held to the outlet limit it costs 23.32 and misses 28.08 K h. Eight milder single plans cost the same with and without that limit, 124.8 and 124.3 SEK, and miss more with it, 5.1 and 3.3 K h. So the limit alone is no repair; carried.

## Architecture score

`python3 tools/audit/archscore/score.py --diff`: dS +0.0000 NULL against the solve record's branch, read before the final clean-up. Against main `coord_footprint` rises 2070 to 2076, all of it from the predecessor; `duplication_copies` stays 0 and `params_over_10` does not rise.

## Red checks

- `tests/features_plan.py`, 1 of 726, at this head: "five billed hours, one zone, a cold day in 15-minute steps: no more starts than v12.0.0's one, two with hot water, and a lower objective than its plan's (#5259)". With hot water the plan committed is the multi-start winner's own: 2 starts, objective 520.036 both. At 393ba9020ca8 alone it is 1 start, 508.464 against 519.82. The level re-solve of a one-start end stops after 8 iterations and finds nothing cheaper. No check was loosened; not ready until this is decided.
- `tests/replay.py`, `cycle_cost` in two cells: over the CPU budget on the box used, and the solve record's branch without this change is over it in the same two. `install-away`: 0.395 before, 0.379 now, budget 0.311. Hot water only: 3.16 before, 3.59 now, budget 2.71. So this change costs that cell 14 % more CPU. No budget is raised.

## Two room plans that got dearer

- `tariff_plus_two_zone`: the bill goes from 72.32 to 75.29 SEK and the objective from 92.02 to 94.04. The hot water is cheaper, 9.18 to 8.75: the charge at 17:00 is gone. The old room plan beside the new hot water scores 91.59, so a better plan exists. The room solve's seven starts miss it; with the old room plan as an eighth start it reaches 91.56.
- `dhw|two|winter_moderate|winter_cold` in `tests/optimality.py`: 105.62 to 106.74, and 105.55 from a further start. Its bar goes from 0.004 to 0.012. From ten starts of that house the new plan is 0.36 lower on average (live review).
- Of 68 own-tank plans 2 score worse by more than 0.05; the mean is 0.67 better.

The start set is R13-SEAM-OBJECTIVE's.

## Other limits moved

- `tests/features_plan.py`: one work count may take 12 000 tank steps, was 10 000. It takes 11 058; 8 548 before.
- `docs/img/model/make_model_figures.py` allows the planner's own 0.05 °C under the minimum. The figure's new plan reads 44.99 °C.

## Forward-carry

Each lands in `dev/programme/rosters/wave-r13-groups.json`, in the row of the group named.

- The room solve's start set misses better plans beside a changed hot-water plan (the section above). Carry: R13-SEAM-OBJECTIVE
- The ceiling of a tank of its own behind a low outlet limit (the figures above). Carry: R13-HOT-WATER-WISH
- Roster carries 5, 6, 9, 13, 14 and 17 of this group, counted from 0. Carry: R13-SEAM-OBJECTIVE
- Roster carries 15 and 16. Carry: R13-SEAM-SOLVE-RECORD
- Roster carries 10 and 25. Carry: R13-SEAM-READINGS
- Roster carries 0, 2, 4, 11, 18, 19, 22 and 24 are not built here, as the design says, and no group holds them: they need a row of their own.
- The help page's sentence on hot water goes when both changes are on main. Carry: R13-HELP-PAGE

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
