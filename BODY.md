A computer on which a full solve never finishes inside the worker's 30 minutes gets no new plan today: every solve is killed and the pump runs alone. After a killed solve the next one now gets a budget of counted work, in the houses where a shortened plan was shown to be no worse than the pump alone. Every other house is solved in full every cycle, as today. The full solve is tried again as soon as it is expected to fit, and otherwise on a schedule. An install that never had a solve killed gets the same plan as before, except where part 0 moves it.

Design: 93784b8e92e6 (approved, 7737b846). Base: **4a44a6f34277** (`handoff-wip/r12-batch-d-checks`, batch D), stacked.

**Part 0** (its own commit): a hot-water tank that is full before the hour it is asked to be full at cools under it by up to 0.4 K, and no stage could place the small top-up. The hour is now charged and the charge before it is smaller.
**Parts 1 and 2**: the meter, the budget rule and the refusals (`work.py`), the gate, the stored pace, two attributes on the optimization status sensor (`plan_shortened`, `plan_shortened_refused`), the notice, and a worker the system killed for its memory.

**Section 6 of the design is not here.** The coordinator gave the timing of price tiles and of the fuse adviser on a slow machine to `fix-r12-class-close-product-p2`. It was written and has been taken out again; `admit_background`, `price_tiles.py`, `whatif.py` and the card are as on the base. This branch's only measure of slowness is `SolveGate.pace` (`solve_gate.py:97`). p2's own measure should read it there: a full solve is expected to take `gate.pace.need / gate.pace.speed` seconds, as `work._fits` reads it, and is unknown while either is 0.

## Owner decisions open
Both are stated here and not settled by a gate, because the order of 2026-12-25 forbids a gate that exists for one row.

1. **`decision: owner`: two rows of 452 played are worse on hot water.** Matrix rows 21 and 36 have a 50 L tank. In one quarter of the day the shortened plan leaves it 1.42 K and 0.70 K under what the product asks, where the pump alone leaves 0.63 K. Both arms stay over 45 °C, and both rows are better by the one number (−6.23 and −2.81). By the rule "missed hot water is never bought with money" these two block, or the feature stays off for them. A refusal of tanks under a size would do it, and would also refuse the 50 L rows that are better.
2. **`decision: owner`: a day 2 K colder than its forecast.** 42 of 43 rows are better. Row 21 (1.0 kW/K, 50 L) is worse: 103.6 against 61.3, and 0.83 K·h under the comfort floor. Row 52, played by hand with the same loss, is worse too (199.9 against 107.0). Row 1 of the same loss is better (27.7 against 43.7). With a right forecast rows 1 and 52 are better, and row 21 is the one in point 1. A rule through the house's own time constant (mass over loss) is possible; I did not add it.

## Head
992a9923286198fcdd7785510611c6448e82e45e, measured against 4a44a6f34277. The plays ran on earlier commits of this branch. The solver was unchanged after them: 15 of 15 sampled cells gave the same bytes at the minimum budget. What changed later is the hand-over of the pace to its store, section 6 leaving, and texts.

Run at this head's tree and green: `tests/features.py`, `features_plan.py`, `features_model.py`, `features_surface.py`, `finite_boundary.py`, `structure.py`, `typing_ruler.py`, `doc_claims.py`, `class_ratchet.py`, and `env_drift.py --all 4a44a6f3`. The other scripts were green on an earlier commit, but for the ones under Red checks. The box check found nothing to do.

**Merging with main.** Tried on 381da76e7e, thrown away. The base conflicts with main by itself in `optimizer.py`, the card, `docs/dashboard-card.md`, `tests/features_plan.py`, `tests/features_surface.py` and the claims. This branch adds `coordinator.py`, `solve_gate.py`, `sensor.py`, `tests/entities.py` and the six `coord_*` fixtures. For whoever joins them:
- main removed `gate.rerun` and the re-run inside the solve, so `solve_failed` must set `gate.trailing` instead. What Optimize Now then answers (`recovered`) needs a choice. Two checks of `tests/features_plan.py` fail on the merge for this;
- main's `end_solve` takes the mode, and must also clear `gate.record`;
- main's exact-key check of the solved payload needs the two `plan_shortened` keys;
- `inherited_excess_loc` is 768 over a limit of 767 on the merge only.
On that merge typing was 12 of 12, and `features_surface.py` and `card.mjs` passed. `tests/entities.py` and `tests/mutation_table.py` were not finished on it: see Red checks.

## Departures from the design, each measured
1. **Part 0 also fills a tank that has less room than one whole lowest step, and trims later charges.** The design's cure needs an earlier charge in the horizon to cut. Solved again every half hour there is often none left, and a 120 L tank missed the hour by 2.7 to 5.7 K. The step is now the part that fills the tank, as the pump's own thermostat ends it. The later charges give up what the warmer tank has no room for: without that the 52 °C charge limit was passed by 0.45 K.
2. **An external power cap now counts hot water at the level it ships at.** On an install that holds levels to the pump's floor, a hot-water step planned under the floor ships at the floor. The cap was lowered by the planned level, so both together could pass it by up to 0.5 kW. The gap was there before; part 0 reached it.
3. **"Pump too small" reads what a power cap leaves of the day.** The design review asked for caps flat over the day to be played. Of 179 such rows 16 were worse than the pump alone. All 16 need at least 2.32 kWh of heat per kWh the cap leaves; the rows at three times the pump's lowest level need 1.55 and are all better. The rule the design already has (2 kWh per kWh) divides them once it reads the capped day. Those plays used an earlier state of the solver.
4. **The refusal is judged only when a shortened solve is due**, so a healthy install never runs it. `plan_shortened_refused` is then set, and otherwise null.
5. **A shortened solve that is itself killed is followed by the minimum.** The design's rule could ask for the killed size again.
6. **A window area nobody entered** is read as the product's own 10 m², in the rule and in the plant. The prototype read 18 m², which no solve is given. Eight mild days of the default house are admitted by that.
7. **Section 6 is out**, as above.

## Combination matrix
The design's section 5, played with the shipped `refusal()`: a day of solves every half hour at the minimum budget (18750 units), against the pump on its own thermostats, in a plant that is not the model. One number per row: the bill, plus the product's comfort terms, less the end heat at what it costs to make again. Missed hot water is judged beside it and never bought.

| rows | played | better | same | worse | median of the number | bill, alone to plan | starts | hot water short, K·steps | under the comfort floor, K·h |
|---|---|---|---|---|---|---|---|---|---|
| matrix, installs, extra rows | 206 of 206 | 204 | 0 | 2 | −6.11 | 4940 to 2699 | 3870 to 1524 | 466.6 to 3.0 | 0 to 0 |
| crossed features | 189 of 189 | 188 | 1 | 0 | −9.24 | 5975 to 2979 | 4807 to 1228 | 396.2 to 1.9 | 69.2 to 1.0 |
| groups | 8 of 8 | 8 | 0 | 0 | −19.17 | | | 11.7 to 1.4 | |
| half power from 22 to 06 | 49 of 49 | 49 | 0 | 0 | −10.94 | | | 120.1 to 0 | |
| real day 2 K colder than the forecast | 43, sampled | 42 | 0 | 1 | −5.34 | | | 67.6 to 2.8 | |
| 75000 units in place of 18750 | 29, sampled | 28 | 0 | 1 | −7.99 | | | 60.8 to 0.8 | |

The worse row at 75000 units is row 36 again, with the same day as at 18750. The two worse rows of the first line are named under Owner decisions.

Houses that stay as today, by the name the sensor shows (`work.refusal`): a store that makes hot water, a wood coil (both `store_makes_hot_water`), `four_way_valve`, several zones without a store (`zones_without_store`), an Off window (`quiet_hours`), `power_cap_under_lowest_level`, `flat_prices`, `negative_prices`, `little_to_heat` and `pump_too_small`. Each has a check in `tests/features_plan.py`. A house that becomes refused while a shortened plan is in force keeps that plan until a full one lands or `plan_stale_limit_minutes` lets it go.

## Every rule and constant added
| rule or constant | where it comes from | without it |
|---|---|---|
| work is counted, never timed | the same inputs must give the same plan | the plan depends on the machine's load, and no replay repeats |
| a hot-water tank step is 0.25 unit, a step of the charge program 14 | timed beside a unit: 36 to 41 µs a unit, 465 to 623 µs a program step | hot water is free work and the budget runs long |
| a stage starts only if what is left covers a like stage; descents share half of what is left; 40 evaluations a start | the design | one descent spends all, and nothing follows it |
| a run outside a multi-start takes a quarter of what is left; the first cap repair needs a fifth of the budget | the design | late repairs outrun the budget |
| 1800 s | the worker's deadline, already there; now written once | two numbers that can differ |
| first budget 75000, least 18750 units; two thirds of the deadline; down to a power of two | the design's tables | a budget that fits by a hair is killed again |
| tries again after 2, 4, 8 and 24 h; the forecast of the time is trusted for four kills | the design's week table, repeated by `pace` | either no full plan ever, or a kill in every cycle |
| the ten refusals: 8 and 5 kWh a day, 2 kWh of heat per kWh, price spread half the mean, 0.3 kW idle gain, 35 K draw, 50 L | the design's section 4; the capped day is departure 3 | a house is served worse than today |
| notice after 48 shortened plans | one day at the default interval | the user never learns why the plans are worse |
| 1 s for a broken worker to end | its exit code says whether the system killed it | the same solve runs again inside Home Assistant, with the same memory |
| part 0: 8 hours a plan, 13 halvings | bounds the tank walks; under 1 W | an unbounded number of walks |
| 0.15 kW (`runs.LEAST_HOT_WATER_KW`) | was written in place; now named and shared | two copies |
| the pace is stored | a restart must not repeat the kill | half an hour without a plan after every restart |

No setting, no budget raise, no policy file. `tests/structure_budgets.json` is recorded down only.

## Mutation proof
Each edit was made in a copy of the head, and the block of `tests/features_plan.py` that names the behaviour was run beside its unedited run, which passes. (`tools/audit/seat/mutant_run.py --probe` with `python3 tests/worker_deadlines.py` proves nothing here: that file runs no check by itself, `tests/features_plan.py` and `tests/features.py` call it.)

| edit | red |
|---|---|
| no missed hour is held (`dhw_charges.py`, `_HELD_HOURS = 0`) | 9 of 11, first: "a 200 L tank from 50 C ... the hour it is asked to be full at is met", miss 1087.0 |
| later charges are not trimmed (`dhw_charges.py`) | 4 of 11, last: "a later charge keeps what the warmer tank has room for ..." |
| the cap is lowered by the planned level (`optimizer.py`, the line reverted) | 1 of 12: "a power cap is lowered by the hot water that ships ..." [0.8, 0.8, 0.3] |
| the solve is not paced (`coordinator.py`, the line reverted) | "a computer that never finishes a full solve gets a plan ..." and "a cycle stores the pace a kill leaves ..." |
| any failure counts as a kill (`solve_gate.py`) | 1 of 20: "a stalled reply and the solver's own error are no kills ..." |
| a refused house gets a budget (`work.py`) | 1 of 17: "a full solve that does not fit is tried again after 2, 4, 8, then every 24 hours ..." |
| no pump is too small (`work.py`) | 3 of 17, first: "a pump that a power cap leaves too small for the day is refused as one that is ..." |

The first row is also the failing test first: at the base the same check reads 1087.0.

My own operators over the changed production lines (comparisons, guards, constants, arithmetic, deleted calls), against the new checks alone: 310 killed, 141 survived. Checks were added for the gaps that mattered. The full set was not run again after that.

## Null control
Without a budget the branch gives part 0's plan byte for byte in 15 of 15 sampled cells. Against the base, 57 scenarios show no unclaimed drift. Part 0 moves 23 value fixtures, all claimed. Parts 1 and 2 move no value: the six `coord_*` fixtures gain the two attributes and nothing else.
Part 0's own null: a plan with no missed hour is returned as it came.

## Figures
- refused weeks moved, 0: `python3 dev/audit/harnesses/r12_slow_device_cycles.py pace`
- the matrix table: `python3 dev/audit/harnesses/r12_slow_device_cycles.py play rows OUT 0/1 18750,alone`, then `python3 dev/audit/harnesses/r12_slow_device_cycles.py tally 18750 OUT`; the other lines with the sets the file's head names
- the harness's own check: `python3 dev/audit/harnesses/r12_slow_device_cycles.py --self-test`
- drift: `python3 tests/env_drift.py --claims-only 4a44a6f34277`
- the budgets: `python3 tests/structure.py`

## Architecture score
`tools/audit/archscore/` cannot score this tree, nor its base: see Red checks. With its writer analysis of the hub left out on both sides, dS was −0.0093, and the only row that rose was `coord_footprint`, 2469 to 2485. That was then paid by handing the store functions the gate and not the coordinator: it is now 2472. The total was not measured again. The 3 left are in the coordinator's solve path. `class_excess_loc` and `module_excess_loc` fall.

## Unpinned sites
130 sites, each to be pinned by `mutation-autofix`:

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
- `custom_components/heatpump_optimizer/dhw_charges.py:575 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:591 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:592 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:593 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:593 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:597 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:599 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:600 CMP_BOUND*3`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:600 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:602 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:185 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:191 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:193 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:686 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1457 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1697 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1697 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/runs.py:42 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:206 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:226 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:230 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:296 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:297 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:36 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:38 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:40 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:42 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:45 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:53 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:76 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:76 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:76 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:82 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:82 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:89 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:89 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:92 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:96 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:100 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:100 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:104 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:107 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:108 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:108 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:110 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:110 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:115 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:120 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:129 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:139 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:146 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:150 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:171 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:171 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:176 CMP_BOUND*3`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:176 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:181 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:181 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:183 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:183 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:188 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:188 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:193 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:195 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:195 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:197 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:198 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:199 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:199 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:199 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:201 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:201 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:206 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:207 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:209 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:214 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:216 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:226 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:236 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:238 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:240 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:240 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:242 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:242 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:245 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:246 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:248 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:248 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:248 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:250 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:250 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:252 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:265 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:267 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:270 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:271 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:274 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:275 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:275 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:279 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:281 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:282 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:282 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/work.py:284 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/worker_pipe.py:74 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/worker_pipe.py:85 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/worker_pipe.py:92 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/worker_pipe.py:94 RETURN_DEL`: pinned by `mutation-autofix`

## Red checks
Not one of these is new on this branch, except as stated.
- `budget-raise-gate`: red for the spans of `tests/features_frozen_budgets.json`, which batch D raises against main. `git diff 4a44a6f34277 HEAD -- '*budgets.json'` shows this branch touches `tests/structure_budgets.json` alone, downwards. No cheaper detector is owed here: the base's own handoff answers for its raise.
- `governance / wave-script` (AGREEMENT, `agreement_py restore`) and `ledger` (STALE PIN, `entity.py:device_naming RETURN_DEL ebb2c8e1`): both predicted against main, and both the same on 4a44a6f34277 without this branch. `body_push.sh` refused this body for them alone, so it stands at `handoff-wip/r12-owner-slow-device-fallback-body` and not at `handoff-body/`. The cheaper detector is that predictor, which already ran. Batch D owes the repair: the first has none in a branch, by the predictor's own words, and the second is one ledger file to delete.
- the merged tree does not exist: the base conflicts with main (see Head).
- `prepr.sh`'s carry step reads the round 11 roster and so knows none of the destinations below. All are groups of `dev/programme/rosters/wave-r12-groups.json` at `handoff/audit-r12-roster`.
- `tests/entities.py` was **not finished**. Its CI-ratchet part derives the archscore vector, and on the base without this change that passes 4 GB of memory in `hub_solve_writes` (`tools/audit/archscore/`, `_handed` and `_propagate`). On main 659aa761 the same step takes 418 s and 755 MB, with the scorer identical. The cause is in batch D's tree. The freeze check could therefore not be read to its end. The one FAIL seen before that point is the next line.
- unpinned mutation sites over the limit: 1139 on the base against a limit of 779; this branch adds the 130 above and removes some. Main has 474.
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
