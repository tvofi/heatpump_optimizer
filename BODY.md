A computer on which a full solve never finishes inside the worker's 30 minutes gets no new plan today: every solve is killed and the pump runs alone. After a killed solve the next one now gets a budget of counted work, in the houses where a shortened plan was shown to be no worse than the pump alone. Every other house is solved in full every cycle, as today. **A computer that finishes its solves gets the same plan as before**, with one exception, departure 2: under a power cap, on an install that holds levels to the pump's floor, the cap is no longer passed.

Design: 93784b8e92e6 (approved, 7737b846). Base: **4a44a6f34277** (`handoff-wip/r12-batch-d-checks`, batch D), stacked. Second round, after the verdict e72f195c on 992a992328.

## The three blocking findings

1. **A day 2 K colder than forecast: the cause is repaired.** A plan spends what the house holds down to its comfort floor. A house that reaches its floor that day went under it. The next solve sees the miss after a cycle, and what it then buys passes the slab first. So the solve interval hardly matters: a house of 0.7 kW/K went as far under at 15 minutes as at 30. A shortened solve now keeps a reserve above every floor (`work.reserve_k`): how far 2 K takes the house in that time, by its own loss, mass and slab. No fitted number.

   | house, day 2 K colder | pump alone | before | now | under the floor, K·h |
   |---|---|---|---|---|
   | row 21, 1.0 kW/K | 61.3 | 103.6 | **54.6** | 0.83 to 0 |
   | row 52, 1.0 | 107.0 | 199.9 | **60.4** | 1.65 to 0 |
   | row 21, 0.7 | 45.8 | 91.5 | **42.2** | 0.87 to 0 |
   | install 12, 0.85 | 135.0 | 185.8 | **64.7** | 1.62 to 0 |

2. **Row 21's hot water: the cause is repaired.** The tank did not run empty. It was full an hour early, cooled 1.42 K before the hour it is asked to be full at, and the top-up was less than the pump can make. The draw plays no part: the miss is 1.42 K at 100, 150 and 200 L a day. Where nothing of the early charge can stay beside a lowest step, the hour now takes the whole charge. Row 21 is 0 K short (the pump alone 0.63, v11.2.0 in full 2.06), and so is its tank in houses of 0.15 to 1.0 kW/K on the colder day. Row 36 stays at 0.70 against 0.63, which the ruling of 26 December passes; nothing is built for it.
3. **Part 0 runs only in a shortened solve.** All 57 golden scenarios are byte-identical to the base, but for the two new attributes in the `coord_*` files. The 23 claims of part 0 are withdrawn, and so are the edits it forced in the card test, `tests/features.py` and one diagram.

**The admission condition of ruling (a)** is `work._held_refusal`, asked once, with limits from the comfort band and the draw. A house is refused where the reserve is all of its comfort band (`house_cools_too_fast`). A tank is refused where the most drawn in one plan step is more than it holds between its charge limit and what the tap needs (`tank_empties_in_a_step`). Both names reach the user in `plan_shortened_refused`.

- I first built the ruling's own wording: what one *cycle* loses against the mass, and one cycle's draw against the tank. The plays contradict it. At a solve every 2 hours, houses of 0.4 kW/K and tanks of 80 L were all better, and it would have refused them.
- With both causes repaired, neither condition refuses a row of the matrix. They stand for what a repair cannot reach.

The released fault of the full solve is on `probe/r12-slow-device-full-solve-v1120`: v11.2.0 loses row 21 by itself on both days.

## Owner decisions open

`decision: orchestrator`. **Two houses are slightly dearer than the pump alone, and I found no physical condition that names them.** Neither is a row of the matrix: I made them by giving a row another loss or floor. The first is 0.4 to 0.5 dearer on a right forecast too; its neighbours at 0.15, 0.5 and 0.7 kW/K are cheaper than the pump alone on the colder day.

| house, day 2 K colder | pump alone | shortened, own prices and two null draws | right forecast |
|---|---|---|---|
| row 21 at 0.3 kW/K | 22.17 | 22.34, 23.08, 22.88 | 17.81 to 18.22 and 18.29 |
| row 72 with a floor of 20 °C, 1 K under its target | 20.95 | 23.45, 23.28, 23.54 | 20.69 to 20.68 and 20.41 |

Both stay over their floor, and both get hot water that the pump alone misses (on the colder day 2.89 and 0.94 K·steps to 0). Row 9 with the same 1 K band is worse too (43.5 to 45.4); rows 5, 13, 39, 45, 60 and 63, and installs 25 and 135, with that band are better. A limit on the band would be fitted to these rows. I recommend to accept them.

## Head

019f403f1567e6a8eb37391b40ba30e9f9c1cb52

Measured against 4a44a6f34277. The plays ran on a tree with the same solver, reserve and refusals: every one of the harness's rows gets the same answer from both.

Run on this head's code and green: `tests/features.py`, `features_plan.py`, `structure.py`, `typing_ruler.py`, and `doc_claims.py`. Green on this round's first commit, before the two refusals read the tank through the store view: `env_drift.py --all 4a44a6f34277`, `features_model.py`, `features_surface.py`, `features_inputs.py`, `features_actuation.py`, `finite_boundary.py`, `class_ratchet.py`. That later change moves no answer on any harness row. `harness_headers.py` has its one known failure. Not run: `entities.py`, `golden.py`, the card tests, the gate.

**Merging with main.** Tried on 381da76e7e, thrown away. The base conflicts with main by itself in `optimizer.py`, the card, `docs/dashboard-card.md`, `tests/features_plan.py`, `tests/features_surface.py` and the claims. This branch adds `coordinator.py`, `solve_gate.py`, `sensor.py`, `tests/entities.py` and the six `coord_*` fixtures. For whoever joins them:
- main removed `gate.rerun` and the re-run inside the solve, so `solve_failed` must set `gate.trailing` instead. What Optimize Now then answers (`recovered`) needs a choice. Two checks of `tests/features_plan.py` fail on the merge for this;
- main's `end_solve` takes the mode, and must also clear `gate.record`;
- main's exact-key check of the solved payload needs the two `plan_shortened` keys;
- `inherited_excess_loc` is 768 over a limit of 767 on the merge only.
On that merge typing was 12 of 12, and `features_surface.py` and `card.mjs` passed. `tests/entities.py` and `tests/mutation_table.py` were not finished on it: see Red checks.

## Departures from the design, each measured

1. **Part 0 also fills a tank that has less room than one whole lowest step, trims later charges, and moves a charge that cannot stay to its hour.** It acts only under a budget.
2. **An external power cap now counts hot water at the level it ships at.** On an install that holds levels to the pump's floor, a hot-water step planned under the floor ships at the floor. The cap was lowered by the planned level, so both together could pass it by up to 0.5 kW. The gap was there before; part 0 reached it.
3. **"Pump too small" reads what a power cap leaves of the day.** The design review asked for caps flat over the day to be played. Of 179 such rows 16 were worse than the pump alone. All 16 need at least 2.32 kWh of heat per kWh the cap leaves; the rows at three times the pump's lowest level need 1.55 and are all better. The rule the design already has (2 kWh per kWh) divides them once it reads the capped day. Those plays used an earlier state of the solver.
4. **The refusal is judged only when a shortened solve is due**, so a healthy install never runs it. `plan_shortened_refused` is then set, and otherwise null.
5. **A shortened solve that is itself killed is followed by the minimum.** The design's rule could ask for the killed size again.
6. **A window area nobody entered** is read as the product's own 10 m², in the rule and in the plant. The prototype read 18 m², which no solve is given. Eight mild days of the default house are admitted by that.
7. **Section 6 is out**, as above.
8. **The reserve** is not in the design. Finding 1 asks for a cure or a refusal.

## Combination matrix

A day of solves every half hour at the minimum budget (18750 units), against the pump on its own thermostats, in a plant that is not the model. One number per row: the bill, plus the product's comfort terms, less the end heat at what it costs to make again. It is scored on the user's own floors, not on the raised ones. Missed hot water is judged beside it and never bought.

| rows | played | better | same | worse | median of the number | bill, alone to plan | starts | hot water short, K·steps | under the comfort floor, K·h |
|---|---|---|---|---|---|---|---|---|---|
| matrix, installs, extra rows, right forecast | 206 | 205 | 0 | 1 | -6.08 | 4940 to 2693 | 3870 to 1540 | 466.6 to 1.5 | 0.0 to 0.0 |
| crossed features | 189 | 188 | 1 | 0 | -9.99 | 5975 to 3010 | 4807 to 1211 | 396.2 to 1.6 | 69.2 to 1.0 |
| zone groups | 8 | 8 | 0 | 0 | -18.67 | 241 to 104 | 204 to 59 | 11.7 to 0.8 | 0.0 to 0.6 |
| half power from 22 to 06 | 49 | 49 | 0 | 0 | -10.85 | 2774 to 1659 | 1540 to 260 | 120.1 to 0.0 | 0.0 to 0.0 |
| fast-losing houses, 0.15 to 1.0 kW/K, floors of 17, 19 and 20 °C, day 2 K colder | 62 | 60 | 0 | 2 | -50.36 | 3812 to 2015 | 3274 to 437 | 95.1 to 0.2 | 467.6 to 1.2 |
| matrix rows, day 2 K colder | 34, every fifth | 34 | 0 | 0 | -5.35 | 792 to 363 | 744 to 259 | 50.0 to 0.7 | 0.0 to 0.0 |
| power caps flat over the day | 10, every fifth | 10 | 0 | 0 | -13.30 | 643 to 341 | 138 to 47 | 22.0 to 0.0 | 0.0 to 0.0 |
| 75000 units, right forecast | 22, every eighth | 22 | 0 | 0 | -5.33 | 320 to 181 | 509 to 136 | 43.9 to 0.0 | 0.0 to 0.0 |

The worse row of the first line is row 36. The zone groups end 0.6 K·h under their floor in all, where the pump alone ends at 0; each of the eight is still better by the one number. Those of the fast-losing line are the two under Owner decisions. Ten of the 72 are refused by rules that were there before.

Houses that stay as today, by the name the sensor shows (`work.refusal`): a store that makes hot water and a wood coil (`store_makes_hot_water`), `four_way_valve`, several zones without a store (`zones_without_store`), an Off window (`quiet_hours`), `power_cap_under_lowest_level`, `flat_prices`, `negative_prices`, `little_to_heat`, `pump_too_small`, `house_cools_too_fast` and `tank_empties_in_a_step`. Each has a check in `tests/features_plan.py`. Cooling is not planned, and no probe is read by any of these rules.

## Every rule and constant added

| rule or constant | where it comes from | without it |
|---|---|---|
| reserve: 2 K of miss, over the slab's lag and one cycle, at the house's time constant | the ruling's 2 K; the rest is the house's own figures | 0.8 to 1.6 K·h under the floor on the colder day |
| refused where the reserve is all the comfort band | the user's band | a plan with no room to move |
| refused where one step's draw is more than the tank holds | the tank, the tap's need and the learned draw | a tank no plan can keep warm |
| the hour takes the whole charge where none can stay before it, up to the pump's highest level | the pump and the tank | row 21 short by 1.42 K |
| a hot-water tank step is 0.25 unit, a step of the charge program 14 | timed beside a unit: 36 to 41 µs a unit, 465 to 623 µs a program step | hot water is free work and the budget runs long |
| a stage starts only if what is left covers a like stage; descents share half of what is left; 40 evaluations a start | the design | one descent spends all, and nothing follows it |
| a run outside a multi-start takes a quarter of what is left; the first cap repair needs a fifth of the budget | the design | late repairs outrun the budget |
| 1800 s | the worker's deadline, already there; now written once | two numbers that can differ |
| first budget 75000, least 18750 units; two thirds of the deadline; down to a power of two | the design's tables | a budget that fits by a hair is killed again |
| tries again after 2, 4, 8 and 24 h; the forecast of the time is trusted for four kills | the design's week table, repeated by `pace` | either no full plan ever, or a kill in every cycle |
| notice after 48 shortened plans | one day at the default interval | the user never learns why the plans are worse |
| 1 s for a broken worker to end | its exit code says whether the system killed it | the same solve runs again inside Home Assistant, with the same memory |
| part 0: 8 hours a plan, 13 halvings | bounds the tank walks; under 1 W | an unbounded number of walks |
| 0.15 kW (`runs.LEAST_HOT_WATER_KW`) | was written in place; now named and shared | two copies |
| the pace is stored | a restart must not repeat the kill | half an hour without a plan after every restart |
| the eight older refusals: 8 and 5 kWh a day, 2 kWh of heat per kWh, price spread half the mean, 0.3 kW idle gain, 35 K draw | the design's section 4; the capped day is departure 3 | a house is served worse than today |

Removed: the 50 L floor in the day rule (`_LEAST_TANK_L`). No setting, no budget raise, no policy file. `tests/structure_budgets.json` is recorded down only.

## Mutation proof

This round's lines, each edit on a copy of the head, against the two sections of `tests/features_plan.py` that name them. The unedited copy passes.

| edit | red checks |
|---|---|
| full solves are held to the hour too (`dhw_charges.py`) | 3 |
| the hour gets no more than a lowest step (`dhw_charges.py`) | 1 |
| no reserve (`work.py`) | 2 |
| the slab passes heat on at once (`work.py`) | 4 |
| the cycle does not count (`work.py`) | 4 |
| margins given to the solve are lost (`work.py`) | 1 |
| the configured loss in place of the learned one (`work.py`) | 1 |
| no house is refused for its band (`work.py`) | 2 |
| no tank is refused for its draw (`work.py`) | 3 |
| the gate forgets its interval (`solve_gate.py`) | 1 |

The first round's proof, on lines this round did not touch:

| edit | red |
|---|---|
| later charges are not trimmed (`dhw_charges.py`) | 4 of 11, last: "a later charge keeps what the warmer tank has room for ..." |
| the cap is lowered by the planned level (`optimizer.py`, the line reverted) | 1 of 12: "a power cap is lowered by the hot water that ships ..." [0.8, 0.8, 0.3] |
| the solve is not paced (`coordinator.py`, the line reverted) | "a computer that never finishes a full solve gets a plan ..." and "a cycle stores the pace a kill leaves ..." |
| any failure counts as a kill (`solve_gate.py`) | 1 of 20: "a stalled reply and the solver's own error are no kills ..." |
| a refused house gets a budget (`work.py`) | 1 of 17: "a full solve that does not fit is tried again after 2, 4, 8, then every 24 hours ..." |
| no pump is too small (`work.py`) | 3 of 17, first: "a pump that a power cap leaves too small for the day is refused as one that is ..." |

## Null control

- `tests/env_drift.py --all 4a44a6f34277`: 57 scenarios, no unclaimed drift, no stale fixture. Only the six `coord_*` fixtures move, by the two attributes.
- Departure 2 is not seen by these scenarios.
- A full solve never calls part 0, and a healthy computer's record goes to the worker as it came. Both are checks in `tests/features_plan.py`.
- A plan with no missed hour is returned as it came.

## Figures

- the first two table lines: `python3 dev/audit/harnesses/r12_slow_device_cycles.py play rows OUT 0/1 18750,alone`, the same for `extra` and `crossed`, then `python3 dev/audit/harnesses/r12_slow_device_cycles.py tally 18750 OUT`
- the fast-losing houses: `COLD=2 python3 dev/audit/harnesses/r12_slow_device_cycles.py play fast OUT 0/1 18750,alone`
- the harness's own check: `python3 dev/audit/harnesses/r12_slow_device_cycles.py --self-test`
- drift: `python3 tests/env_drift.py --all 4a44a6f34277`

## Architecture score

Not measured this round. `tools/audit/archscore/` runs out of memory on this tree and on its base: see Red checks. `tests/structure.py` passes with the budgets of the first round.

## Unpinned sites

145 sites. The jobs of `mutation-autofix` pin those a test kills. I tested ten edits of this round's lines (above); a site that survives needs a check of its own.

- `custom_components/heatpump_optimizer/boost.py:905 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:908 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:915 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2008 RAISE_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2206 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:171 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:420 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:520 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:524 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:528 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:528 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:531 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:532 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:538 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:540 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:545 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:550 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:561 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:567 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:567 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:570 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:572 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:573 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:578 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:594 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:595 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:596 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:596 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:600 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:602 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:603 CMP_BOUND*3`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:603 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:605 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:185 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:191 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:193 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:686 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1457 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1697 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1697 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/runs.py:42 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:208 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:213 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:229 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:233 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:299 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:300 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:41 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:43 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:45 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:47 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:50 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:58 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:81 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:81 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:81 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:87 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:87 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:94 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:94 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:97 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:101 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:105 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:105 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:109 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:112 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:113 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:113 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:115 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:115 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:120 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:125 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:134 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:144 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:151 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:155 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:176 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:176 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:181 CMP_BOUND*3`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:181 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:186 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:186 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:188 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:188 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:193 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:193 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:198 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:200 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:200 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:202 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:203 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:204 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:204 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:204 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:206 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:206 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:211 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:212 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:214 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:219 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:221 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:229 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:231 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:233 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:243 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:245 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:247 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:247 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:249 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:249 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:252 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:253 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:255 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:255 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:255 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:257 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:257 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:259 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:269 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:269 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:273 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:280 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:282 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:287 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:287 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:289 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:292 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:292 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:294 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:307 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:309 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:312 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:313 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:316 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:317 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:317 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:321 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:323 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:324 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:324 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:326 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/worker_pipe.py:74 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/worker_pipe.py:85 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/worker_pipe.py:92 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/worker_pipe.py:94 RETURN_DEL`: pinned by `mutation-autofix`

## Red checks
Not one of these is new on this branch, except as stated.
- `budget-raise-gate`: red for the spans of `tests/features_frozen_budgets.json`, which batch D raises against main. `git diff 4a44a6f34277 HEAD -- '*budgets.json'` shows this branch touches `tests/structure_budgets.json` alone, downwards. No cheaper detector is owed here: the base's own handoff answers for its raise.
- `governance / wave-script` (AGREEMENT, `agreement_py restore`) and `ledger` (STALE PIN, `entity.py:device_naming RETURN_DEL ebb2c8e1`): both predicted against main, and both the same on 4a44a6f34277 without this branch. `body_push.sh` refused this body for them alone, so it stands at `handoff-wip/r12-owner-slow-device-fallback-body` and not at `handoff-body/`. The cheaper detector is that predictor, which already ran. Batch D owes the repair: the first has none in a branch, by the predictor's own words, and the second is one ledger file to delete.
- the merged tree does not exist: the base conflicts with main (see Head).
- `tools/audit/seat/body_push.sh` may refuse this body again for those two alone.
- `prepr.sh`'s carry step reads the round 11 roster and so knows none of the destinations below. All are groups of `dev/programme/rosters/wave-r12-groups.json` at `handoff/audit-r12-roster`.
- `tests/entities.py` was **not finished**. Its CI-ratchet part derives the archscore vector, and on the base without this change that passes 4 GB of memory in `hub_solve_writes` (`tools/audit/archscore/`, `_handed` and `_propagate`). On main 659aa761 the same step takes 418 s and 755 MB, with the scorer identical. The cause is in batch D's tree. The freeze check could therefore not be read to its end. The one FAIL seen before that point is the next line.
- unpinned mutation sites over the limit: 1139 on the base against a limit of 779; this branch adds the sites above and removes some. Main has 474.
- `tests/dst_checks.py`: 8 fail, the same 8 on the base.
- `tests/harness_headers.py`: 1 fail, `dev/audit/rounds/round4/D10/qs_rules.py`, the same on the base.
- the red history was not read here (`skip red-history`, UNCHECKED), which is no pass.
- `tests/mutation_table.py` was not run on the merge with main, as there is no clean merge.

## Forward-carry
- osd-1: the 70 °C combi store in cold weather (`custom_components/heatpump_optimizer/thermal_model.py`). Carry: R12-SEAM-solver-tank-credit
- osd-2: the solve frame must carry `Work` (`custom_components/heatpump_optimizer/work.py`). Carry: R12-MOVE-M6-SOLVE-FRAME
- osd-3: the plant's two repairs and `readable()` (`dev/audit/harnesses/r12_slow_device_cycles.py`). Carry: R12-OWNER-CIRCULATION-PLANNING
- osd-4, osd-5: the refused combi stores, and the plan behind a four-way valve or in several zones without a store (`custom_components/heatpump_optimizer/work.py`, `refusal`). Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- osd-6: `hub_solve_writes` needs over 4 GB on batch D's tree (`tools/audit/archscore/`). Carry: R12-CLASS-CLOSE-GOV
- osd-7: where part 2 of that group reads how slow the computer is, `SolveGate.pace` (`custom_components/heatpump_optimizer/solve_gate.py`). Carry: R12-CLASS-CLOSE-PRODUCT

## Friction
`none`

## Contribution licence
- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
