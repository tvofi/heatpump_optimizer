A day temperature above 21 °C now makes the rooms warmer, and the saving is measured against one reference house (group R13-SEAM-OBJECTIVE, ADR-R13-005, design 8c7c8e0912).

**What a home sees.** With 21 °C or less by day, and away, every plan is the same to the last bit. Above 21 °C the rooms get warmer at the next plan, and the day costs more: on simulated winter days 22 °C gave 0 to 0.7 °C for 2 % less to 11 % more money, 23 °C gave 0 to 1.1 °C for 2 % less to 23 % more. Where the pump already runs flat out nothing changes, and a day billed by power peaks may not get warmer. The help text of the setting says so. Booked months, and the open one, keep their two columns and state no saving: their reference was another one.

1. Every start of a solve is brought inside its pinned and capped steps before the starts are ranked, and the price missing heat is bought back at stops at 0, so a day of negative prices no longer credits lost heat. Closes #5087 Closes #5253
2. The pull to the target is counted over the band from at most 21 °C. A warmer wish used to widen that band and so weaken its own pull: a cold day read 20.25, 20.21 and 20.18 °C of room at 21, 22 and 23 °C. Part of #4451, which stays open: its own finding, the sag before the evening at 21 °C, is untouched.
3. `heat_price.tank_stores` is the one list of the tanks whose heat counts at a plan's end, and what of it survives; the score, the saving and the month's stored line read it. A tank that is no store is on no list. Closes #5089
4. The start of the settlement is what the same thermostat makes of the measured start: its kWh and its end come off. `EndGap` and `_start_gap_cost` are gone. Beside hot water the reference's rooms get what the pump has left. `REFERENCE_BASIS` is 8. Closes #5234

## Head

2cb676399751d973948345111da60878bf4678e6

## Mutation proof

Every mutant `tests/mutation_table.py` makes on the lines this change adds or edits is pinned in `tests/mutation_ledger/`; none is left: 23 killed, one triaged as equivalent, its old verdict re-keyed. By hand, one edit each, run against the two new sections of `tests/features_model.py`:

- starts not clipped: FAIL "a day with pinned steps ranks no start that breaks a pin" (6.0 kW past a pin) and the start at its bound
- the band from the wish: FAIL "a day temperature of 22 C makes the rooms at least 0.05 K warmer than 21, and 23 than 22"
- the band at 21 both ways: FAIL all five nulls, 20, 21, the weekend day of 19.5, away, the group of 18
- the reference's own walk keeps the wood tank, or its end keeps its own wood side: FAIL "a house run by the reference's own thermostat saves 0", and the held start
- the rooms draw the whole pump beside the tank: FAIL three (2.92 kW of 2.5)
- the first guess under the tank's rest: FAIL "a solve's first guess stays the thermostat with the whole pump"
- the held start with the whole pump: FAIL two
- the start's kWh, or its end, left out: FAIL "saves 0"

## Null control

The base against this change, 34 kinds of house (zones, tanks, valves, hot water, a small pump, wood, gas, a slab on the pump's side, three zone groups, combi stores), every step of power, the score and the solver's work compared to the last bit:

| case | cold and moderate day, 15 min | peak tariff, spring, negative prices, start price, 30 min |
|---|---|---|
| 21 °C | 0 of 68 move | 0 of 136 |
| 20 °C | 0 of 68 | 0 of 136 |
| a weekend day of 19.5 °C beside 23 on weekdays | 0 of 68 | 0 of 136 |
| away without a return, 23 °C at home | 0 of 68 | 0 of 136 |

Goldens: 50 of 57 move, in `baseline_cost`, `deferred_energy_cost`, `predicted_savings` and `savings_percentage` alone; no schedule, trajectory, score or predicted cost moves, `away_setback` included. They are claimed in `tests/golden/claimed_drift.txt`. The solution-quality certificates of `tests/optimality.py` print the same figures at both ends.

## Figures

`none` registered; the numbers above and below come from these, run from the root with the base checked out beside it:

- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r13_objective.py --before <base>`, with `--only null,self`, `--only warm`; its `null` at 21 °C on its own base is the control
- the prices of 22 and 23 °C: `--only warm --near 1`, 34 kinds of house on two winter days, the range of the day's bill and of the mean room by day; it holds the designer's own rows, 68 and 20 houses at the mean of three targets (-1.1 to +10.5 %, 0 to +20.7 %)

| | before | after |
|---|---|---|
| rooms by day at 22 °C against 21, 68 houses | 5 warmer, 7 cooler (designer's rows) | 49 warmer, 0 cooler, +0.23 K, +3.0 % (-1.1 to +10.9 %) |
| at 23 °C | 4 warmer, 7 cooler of 20 (designer's rows) | 54 warmer, 0 cooler, +0.48 K, +7.5 % (-1.7 to +22.5 %) |
| a house run by the reference's own thermostat has to save 0: flat price | median 0.83, worst 4.71 | 0.00, 0.00 |
| the same, cold day | 2.43, 5.65 | 2.13, 6.03 |
| the same, moderate day | 1.75, 4.85 | 0.73, 2.45 |
| the reference over its pump | 0.431 kW | 0.000 kW |

What is left on a day of prices is the hour the heat was bought in; on the cold day one wood house reads 0.38 further from 0 than the worst before, as the design accepts.

Not built, by the approved design, and left open: #4658, #5086, #5088, #5328, #5329, #5331, #5332.

Two things differ from the design's text:

- A second heat source cheaper than the pump caps the price of the start's kWh, as it caps the end's. Without that an unlimited cheap source read a saving above the reference's whole bill (108.91 of 99.71), which a check of #4001 refuses.
- The physics oracle now compares a flat-price plan with the same thermostat from the same start. Uncapped the saving equals the walls' loss avoided to 0.002; with the caps a plan that keeps a warm start's heat above them is debited that heat (0.65 on 15.33 in the oracle's two-floor house, where the former formula read 0.00).

## Lines of optimizer.py

For the join with refs/heads/handoff-wip/r13-batch-chain 4ebd07aa36d, by this head's line numbers:

| lines | where |
|---|---|
| 59, 67 | imports |
| 1082 to 1252 | the held reference: `_level_held_state`, `_thermostat_held_state`, `_held_reference`, `_reference_room_kw` (new), `_held_at_valve_top`, `_pump_unreachable`, `_held_unreachable` |
| 1687 to 1690 | `_multi_start_minimize` |
| 2292 | `EndGap` gone |
| 3328 to 3330 | `_refill_price` |
| 3524 | `_framed`, one argument |
| 3766 to 3785 | `_terminal_cost` |
| 5098 to 5102 | `_solve_objectives`, the band alone |
| 5295 to 5297, 5350 | `_solve_with_dhw`, the first guess and the end's caps |
| 5373 to 5435 | `_settlement_caps` |
| 5561 to 5565 | the end's price, `_deferred_energy_cost` |
| 5618 to 5690 | `_compute_baseline_power` |
| 5708 to 5733 | `_settle_horizon`; `_start_gap_cost` after it is gone |
| 5750 to 5758 | `_stored_thermal_energy` |

## Architecture score

Architecture score: dS +0.0000 NULL

No metric and no tripwire moves. `class_excess_loc` falls from 13699 to 13643, `module_excess_loc` from 16384 to 16348.

## Unpinned sites

`none`

## Red checks

The red history of earlier pull requests was not read here: the box's body lint could not reach it.

`none` known at this head. It conflicts with main 463533c559 in tests/profiles.py alone, as its base does; the chain's join keeps both sides.

## Forward-carry

Each lands in its group's entry in `dev/programme/rosters/wave-r13-groups.json`:

- below 21 °C the old fault stays: 8 of the designer's 68 houses are 0.06 to 0.14 K warmer at 20 than at 21. Carry: #4451
- heat a plan holds above the caps at the end is worth nothing against a thermostat that spends it; the caps of a two-floor house lie under its own steady slab. Carry: R13-SAVING-HOUSE
- the thermostat's demand, its held start and the settlement's caps still read the configured heat from people where a learned day is known. Carry: R13-SAVING-HOUSE

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
