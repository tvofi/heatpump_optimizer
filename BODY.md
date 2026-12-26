Part 1 of R12-OWNER-EMITTER-CONDUCTANCE: what the emitters behind a mixing valve take from the store may follow what the house's own tank shows. Built on batch D1 `32ae616ba0b6417f140332b352d3b14cf1afbd12` with main `381da76e7e8f303993c2fafa6b79775b8ae1e422`; main `4fe49cec1b177c99a1ce6b30aefd8552b31e5b49`, which holds that batch, is merged in (one registry line in `tests/entities.py` was the conflict). Its production code differs from the measured base in the version and one comment. Architect note: `design.md` at `b6f41676ae82a0b044dcd4c339415b4a00e4e70b`; verdict `b6de15e71d`, Design review: approve.

Today's figure is the pump's nameplate over 15 K, 3 to 10 times too strong in the measured house, so the plan keeps the store too cool and a floor stays cold. `emitters.py` now owns the figure between two ends: that one, and one sized on the configured loss. `emitter_evidence.py` moves the house between them, and only while a floor is cold and the store is what holds the heat back. Every house starts at today's bits.

## Head

66f336f9936f996d850bf04a73f82d111ad86639

## Repair after the first fix review

The review of `2cfa042c3a9c90bed268f540a48a3fa110d12255` blocked on one finding: `valve_flow_written` was true in a one-zone house with a stored flow target, where the coordinator never writes the valve. The field and the coordinator now ask one predicate, `mixing_valve.flow_needs_two_zone`. No new rule, threshold or constant: the predicate is the coordinator's existing condition, moved. Without it the reviewer's house moved behind a shut thermostat and got worse by 2.79 (their measurement).

- Failing test first, before the fix: `1 of 779 FEATURE CHECKS (MODEL SEAM) FAILED`, the new check.
- Guard removed from the field (`emitters.emitter_setup`): the same check fails. The predicate as `return False`: the same check fails. The predicate without `not two_zone`: the check of a written flow from the entry fails.
- Row `one_rad_mid_trv19` on `r12_emitter_rows.py`, mode `smart_write`, the field read from `from_config` with `two_zone_mode: off` and kind `flow`: starts 0, 0.2, 0.4 give 14458.81, 14458.30, 14458.72, each equal to `today`; `store_not_the_limit`, no move. The full table is not rerun: the fix changes one-zone houses with kind `flow` only.
- Architecture score against `2cfa042c`: `dS +0.0000 NULL`; against main: `dS +0.0629 IMPROVES`, as before.
- Checks at the repaired tree: `features_model.py` 779, `finite_boundary.py` 165, `config_flow_steps.py` 1302, `doc_claims.py` 487, `entities.py` 3401 checks passed; `structure.py` passed; `generality_matrix.py` `rows=73 passed=73 failed=0`; `r12_emitter_null.py --base` main `rows=73 differing=0`; `r12_emitter_coverage.py` `levels=236 unplaced=0`; `mutation_table.py --pin-killed` `2 pinned, 0 left unpinned`, one stale row for the coordinator's old line removed.

The sections below describe `2cfa042c` except where this one or the matrix says otherwise.

## What it does to a house

`dev/audit/harnesses/r12_emitter_rows.py`: the product's solver and the product's learner, 15 minutes, 72 h, against an own plant. The one number is the bill plus the solver's comfort terms on the plant's true floors, less the stores' end heat at what it costs to make again. Noise is today's spread over the three starts.

148 rows ran: 39 move, 37 of them better and 2 within the noise; 109 keep today's bits; none is worse, and no single start is worse than its own today. The 39 ran at all three starts. The other 109 ran at the first start; every one of them that the note also ran under its evidence rule gives the note's number to the last digit there, and the note has them unmoved at the other two starts. The hot water's lowest temperature stays 44.4 degC.

Two rows go over the 23 degC maximum where today does not, `measured_hot_valve` and `measured_trv21_hot_curve`: a comfort limit by the coordinator's decision of 25 December, which tvofi may change. Hours under plus over fall from 78.9-83.8 to 26.2-30.9 Kh and from 86.4-88.9 to 27.7-35.1 Kh.

| Row | Change of the one number | Noise | Under 20 degC, Kh | First move, h |
|---|---|---|---|---|
| `measured` | -11758.4 | 539.4 | 91.3 to 93.0 -> 48.1 to 49.3 | 12, 12, 12 |
| `measured_100L` | -6836.7 | 111.2 | 80.3 to 80.6 -> 52.5 to 53.4 | 12, 12, 12 |
| `measured_hot_water` | -12042.2 | 227.5 | 92.0 to 92.6 -> 45.6 to 49.5 | 12, 12, 12 |
| `measured_flow_write` | -184440.6 | 1.8 | 303.9 -> 147.6 | 12, 12, 12 |
| `measured_heat_low` | -11758.4 | 539.4 | 91.3 to 93.0 -> 48.1 to 49.3 | 12, 12, 12 |
| `measured_cold` | -19419.7 | 354.1 | 126.7 to 127.6 -> 72.5 to 73.8 | 12, 12, 12 |
| `large_flow_write` | -24.5 | 21.6 | 16.9 to 17.1 -> 16.1 to 17.1 | -, 66, - |
| `measured_exchange` | -11987.6 | 567.5 | 94.4 to 95.9 -> 52.7 to 53.9 | 12, 12, 12 |
| `small_pump` | -4710.5 | 97.2 | 82.1 to 82.5 -> 64.1 to 66.2 | 12, 12, 12 |
| `floor_rad_weak` | -358.8 | 82.7 | 12.5 to 13.5 -> 7.2 to 7.9 | 42, 42, 42 |
| `measured_4way` | -14228.7 | 1084.5 | 106.3 to 109.2 -> 61.2 to 65.0 | 12, 12, 12 |
| `measured_trv21` | -11706.1 | 299.3 | 91.9 to 93.1 -> 48.2 to 50.3 | 12, 12, 12 |
| `measured_trv21_hot_curve` | -12668.7 | 838.0 | 86.4 to 88.9 -> 26.8 to 34.8 | 12, 18, 18 |
| `one_rad_trv20` | -461.6 | 59.4 | 11.7 to 12.4 -> 7.1 to 7.9 | 24, 24, 30 |
| `large_flow_write_trv21_all` | +0.0 | 15.1 | 18.4 to 18.6 -> 18.4 to 18.6 | -, -, - |
| `measured_trv21_all` | -8125.5 | 411.1 | 79.3 to 80.6 -> 47.5 to 48.6 | 18, 18, 18 |
| `measured_min19` | -5569.5 | 139.2 | 53.1 to 53.7 -> 18.8 to 20.3 | 24, 24, 24 |
| `large_min21_trv21_all` | -6.1 | 69.1 | 15.1 to 15.7 -> 15.1 to 15.5 | 66, -, - |
| `middling` | -2181.3 | 6.6 | 27.4 to 27.5 -> 3.7 to 3.9 | 18, 18, 18 |
| `large_lossy_floor_heat_low` | -1269.9 | 92.7 | 23.1 to 23.8 -> 9.3 to 9.7 | 24, 24, 24 |
| `large_lossy_top_heat_low` | -4037.5 | 109.1 | 52.9 to 53.6 -> 24.9 to 28.6 | 18, 18, 18 |
| `measured_one_thermometer` | -7792.7 | 80.8 | 76.9 to 77.2 -> 42.8 to 44.2 | 12, 12, 12 |
| `large_trv17_21_flow_write` | -13389.3 | 2.2 | 188.7 -> 174.1 | 12, 12, 12 |
| `measured_coarse_outlet` | -11758.4 | 539.4 | 91.3 to 93.0 -> 48.1 to 49.3 | 12, 12, 12 |
| `measured_big_tank` | -8329.6 | 401.3 | 74.6 to 75.9 -> 41.6 to 43.8 | 18, 18, 18 |
| `measured_4way_coarse_outlet` | -14228.7 | 1084.5 | 106.3 to 109.2 -> 61.2 to 65.0 | 12, 12, 12 |
| `large_trv17_21_open_valve` | -683.0 | 43.0 | 167.8 -> 166.4 to 166.7 | 12, 12, 12 |
| `weak_trv21_19_open_valve` | -334.2 | 162.8 | 36.4 to 36.5 -> 35.1 | 18, 18, 18 |
| `measured_trv21_open_valve` | -9785.3 | 783.4 | 67.8 to 70.5 -> 10.4 to 11.7 | 18, 18, 18 |
| `large_trv20_flow_write` | -4468.2 | 0.2 | 38.2 -> 8.9 | 12, 12, 12 |
| `large_trv21_19_flow_write` | -9788.8 | 2.1 | 66.2 -> 47.4 to 48.2 | 18, 18, 18 |
| `large_trv19_21_flow_write` | -6313.4 | 1.3 | 83.9 -> 60.4 | 12, 12, 12 |
| `large_trv21_17_flow_write` | -19050.1 | 0.9 | 146.2 -> 133.8 | 18, 18, 18 |
| `measured_hot_valve` | -11745.3 | 1426.8 | 78.9 to 83.8 -> 15.5 to 20.6 | 18, 18, 18 |
| `measured_trv21_hot_valve` | -9840.2 | 663.9 | 68.4 to 70.7 -> 10.9 to 11.8 | 18, 18, 18 |
| `measured_mild_sun` | -2750.1 | 313.2 | 38.9 to 40.4 -> 21.1 to 22.0 | 12, 12, 12 |
| `measured_colder` | -18193.0 | 513.4 | 113.6 to 114.8 -> 61.5 to 62.2 | 12, 12, 12 |
| `weak_above_strong_below` | -2919.3 | 243.7 | 118.4 to 119.0 -> 96.6 to 118.8 | 12, -, - |
| `strong_above_weak_below_trv21_all` | -139.3 | 101.8 | 16.0 to 17.0 -> 13.9 to 16.4 | 54, -, 54 |

## Combination matrix

`dev/audit/harnesses/r12_emitter_coverage.py` places all 236 levels of the D12 population; a level nobody placed fails it.

| Setup | Part 1 | Pinned by |
|---|---|---|
| No valve, any zones, store or not | today's bits, `no_valve` | `tests/features_model.py`, the stays; `r12_emitter_null.py` |
| Valve, two floors, radiators above and floor below, or the other way round | evidence | rows `measured*`, `large*`, `small_pump`, `floor_rad_*` |
| Valve, one zone, floor, radiators or unanswered | evidence, the emitter in series with its slab or loop | rows `one_*`; series check |
| Two floors of one kind, or a share of 0 or 1 | today's bits, `one_kind_two_floors` | the stays |
| Two floors, an emitter question unanswered | today's bits, `emitters_unanswered` | the stays |
| Zone groups | today's bits, `zone_groups` | group check |
| Direct slab, combi store, wood furnace, second source on the flow or in a room | today's bits, by name | the stays; the entry check |
| Valve written a flow by the plan | evidence without the outlet condition; at most 45 degC and the pump's maximum outlet, never under today's flow | rows `*_flow_write*`; ceiling checks |
| One zone with a stored flow target (nobody writes the valve) | as a hand-set valve: the outlet condition applies, a shut thermostat moves nothing | `tests/features_model.py`, the one-zone check from the entry; row `one_rad_mid_trv19` |
| Valve written a room target, set by hand, only read, 4-way | evidence through the plan; nothing new is written | rows `*_4way*`; entry check |
| Circulation that stops, thermostats that close, a slow outlet reading | today's bits, `store_not_the_limit` | rows `*_stop*`, `*_night*`, `*_trv*`, `*_slow_outlet` |
| Outlet, tank or pump heat not read | today's bits, `no_outlet`, `no_tank`, `no_pump_heat` | cycle checks |
| Hot water beside space heating | an interval that served both is refused; hot water alone puts no heat into the tank | `measured_hot_water`; reading checks |
| Cooling, defrost, immersion element, circulation read off | the sample is refused | cycle checks; `_learning_frozen` |
| Heat curve, supply set-point, frequency, switch | through the plan only; the fallback set-point and `flow_bias` keep today's bits at every position | fallback check with a bias of 3 K |
| Restart, snapshot, edited settings | position kept; other end points start again at today's figure | store checks |

## The verdict's notes

1. Samples come only from the hours of the last day in which a floor was cold. Check: fourteen warm, throttled hours do not hold back the cold hours after them; its null has the same hours cold.
2. The condition is written as its reason in `outlet_follows`, and 4000 random series compare it with the three sums of squares, at equality too. No movement and no pair say no.
3. The learned bias stays in the written fallback: checked with 3 K at three positions and three temperatures. The note's sentence in 3.4 was wrong and the code's comment states what holds: `curve_supply_temp` reads the nameplate figure, `curve_flow_temp` adds the bias to it.
4. A rise needs hourly pairs that span three hours. Restored with windows enough, two and a half hours move nothing (`collecting`). Counted from the first pair instead, a reading every 5 minutes needed four hours and `middling` lost its cure (2571.6 against 403.6); the span is the same at every cadence.
5. `zone_groups` is a stay by name. 6. The minimum is the entry's `min_temperature`, checked under a widened band. 7. A valve the plan writes is not asked to follow.

## Every rule and constant, and what happens without it

| Rule or constant | Reason | Without it |
|---|---|---|
| Design day 36 K; 34 K for radiators, 14 K for floors; half load 0.85 | the usual design day, flows and exponent 1.3 | they set only where the span ends |
| Series with the slab or loop, stop at 4 times the wanted output | the output wanted must pass both | the curve is 18 K too hot in a one-zone radiator house |
| A floor is cold: under the user's own minimum | nothing to cure otherwise | the note's run: 10 of 21 moving rows worse |
| The outlet follows the tank (a comparison of three predictions) | the store, not a thermostat or valve, holds the heat back | the note's run: 17 of 97 worse |
| Window 1 to 6 h, 0.5 kWh and 1 K of tank | what a thermometer and a meter can tell | steps of the sensor read as draw |
| Errors 0.1 kWh, 30 %, 25 %; three windows; 3 in likelihood | the readings' own error; 20 to 1 | one odd hour moves the house |
| 2 h after a lost reading; readings at most 1.25 h apart | the store moved unseen | its change is booked as draw |
| 45 degC written at most | a floor circuit behind the valve | a floor gets water as hot as the plan asks |

## Where this departs from the note, raised here

- `emitters.py` holds the law, not `valve_store.py`, which had no headroom. `valve_ua` and `two_zone_uas` stay the readers' names; they keep today's expression for a house that has not moved, so such a house pays no call for it.
- `emitter_open_part` (section 9) is not added: it would only serve zone groups, which note 5 holds at today's figure, where `replay_params` works as it is.
- The circuit's own 34 or 14 K spread under a second source, and the 55 degC ceiling, are not added: the `second_source` stay, and the fact that a written flow needs two zones and so a floor circuit, make both unreachable in Part 1.
- The slab starts at the balance of the configured loss instead of 2 K over the room and a draw of 2.5 kW: two constants fewer. That is what moves the runs that differ from the note's.
- `tests/golden/config_flow.json` does not move: its recorded form has no valve.

## The combi key

The combi design's verdict (`refs/heads/design-verdict/r12-owner-combi-layered`, point 8) notes that this stay reads the combi switch, which that design would replace with `combi_store`. `combi_store` does not exist in this tree and that design is at revise, so the stay keeps the switch as its key: `ThermalParameters.dhw_combi_tank_enabled`, whether or not the store is active. Deleting that field breaks the stay's own check in `tests/features_model.py`. The group that replaces the switch names `combi_store` in `emitters.evidence_stay` in the same diff. Carry: R12-OWNER-COMBI-LAYERED

## Mutation proof

`python3 tests/mutation_table.py --pin-killed --base origin/main`: `0 new unpinned site(s)`. Every site the diff adds in `custom_components/` has a row under `tests/mutation_ledger/killed_by/`, written by a run in which its driver went red and a comment-only edit survived; the drivers are `tests/features_model.py` and, for one line, `tests/config_flow_steps.py`. Ten equivalent mutants in nine files under `tests/mutation_ledger/survivor_triage/` are equivalent mutants: the two type-checking guards, a return that is already false, `best >` against `>=` where equal means no move, a clip no reading reaches, and four times the boundary of position 0, where both sides give the nameplate figure (1200 cases compared, none different).

A sweep by hand over the design's targets (86 mutants: each constant, each half of both conditions, every stay, every void rule, the ceiling, the fallback) found the checks that were missing. With them one stays alive beside the control, a comment-only edit: `flow_target_for_indoor` with the old direct-slab test, which gives the same figure to the bit while a direct slab stays at today's value. Part 2 makes it a difference.

## Null control

- `python3 dev/audit/harnesses/r12_emitter_null.py --base <base checkout>`: `RESULT rows=73 differing=0 unit=count`: plans, trajectories, written flows and curves of the D12 covering array through `from_config`, bit for bit against main. With position 1 forced: `RESULT forced_rows=94 moved=23 stays_differing=0 unit=count`, so the harness was looking and no stay moves.
- `r12_emitter_rows.py`: the `today` runs were measured here for 15 rows and equal the note's committed runs on every field, 15 of 15; the other `today` numbers are the note's, from its ref.
- A house at its minimum, a throttled outlet and each missing reading keep position 0 and name the reason.

## Figures

- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0629 IMPROVES` (`coordinator_multiassigned_attrs 96 -> 94`, `literal_clone_copies 88 -> 86`). The base is 0 by definition. A first cut read -0.1057; the clones were one repeated clear in the new module, one widget written twice, and the learner reset written twice in the coordinator, which now has one method.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, no budget raised, the rows that improved are re-recorded in this diff.
- `python3 dev/audit/harnesses/r12_emitter_coverage.py --repo .`: `RESULT levels=236 unplaced=0 unit=count`.
- `python3 dev/audit/harnesses/r12_emitter_rows.py table <file.jsonl>`: `RESULT rows=148 worse=0 unit=count`. Eight runs repeated at the final code equal the first ones on every field.
- `python3 tests/features_model.py`: `ALL 778 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `python3 tests/features.py`: `ALL 6486 FEATURE CHECKS PASSED`.
- `python3 tests/entities.py`: `ALL 3401 ENTITY CHECKS PASSED`.
- `python3 tests/finite_boundary.py`: `ALL 165 FINITE BOUNDARY CHECKS PASSED`.
- `python3 tests/config_flow_steps.py`: `ALL 1302 checks PASSED`; the outlet field's checks failed before the row was added.
- `python3 tests/doc_claims.py`: `ALL 487 checks PASSED`.
- `python3 tests/env_drift.py --all` in drift mode against main: `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`.
- `python3 tests/generality_matrix.py`: `rows=73 passed=73 failed=0`.
- `python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED`, the pinned census at 0 errors.
- `python3 tests/stress.py`: 138 of 139 pass, and every comparison with main passes. The one that fails in this box is `no scenario exceeds its own recorded cost`: `winter/tariff+cycle` at a median 270.6x against 207.3x and `winter/tariff+pv+cycle` at 246.0x against 212.0x. Main alone fails it on the same box for the same two, at 299.3x and 282.5x (a loaded run), and `winter/tariff+cycle` makes 2255829 package calls here against 2255799. A first cut made 10 to 12 % more production calls per solve in houses that never move (`summer/1z/space/valve` 1.123, allowance 1.05). Today's expressions are the direct path again; `summer/2z/space/wood-two-tank` makes 156770 calls against 156753 on main.

## Red checks

`none`

## Unpinned sites

`none`: the ledger tool left no site unpinned.

## Not covered

- A house whose only heat reading is an energy counter and which has no power reading stays at today's figure as `no_pump_heat`. Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Not run: the real house's recorded data; that is the local seat's first check, whether its outlet followed its tank in the cold hours. Carry: R12-OWNER-EMITTER-CONDUCTANCE
- The body lint's red-history step was not read in this box; the pull request's own check reads it.

## Release note text

Houses with a mixing valve: the plan can now learn from the tank how much heat the radiators and floor loops really take, and keeps the tank warmer when a floor is under its minimum. It needs a tank sensor, the temperature after the valve (a new field on the building page) and the heat pump's heat or power. A house with two floors should check both emitter answers on the building preset page; without them nothing changes. Diagnostics (`emitters`) name what is missing. Houses with a wood furnace keep today's behaviour for now.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
