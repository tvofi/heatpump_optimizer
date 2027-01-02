# R13-SAVING-HOUSE: the thermostat's house is carried on, not set back at every plan

Second round. Base `origin/main` 33fe6194ce (main since then: nothing in this seam). After R13-HONEST-SAVING. Shares one step of the basis with R13-SEAM-OBJECTIVE (6f20c0ac05e1).
Prototype in its product shape: `design/r13-saving-house-wip` 851de85b61. Scripts and outputs: `harness/` beside this note. SEK throughout; "off" is shown less true.

**The fault.** Every plan starts the thermostat's house as if it had always stood at the target now in force (`_thermostat_held_state`), and the month books that plan's first steps. So the thermostat never pays for the morning after a cooler night and never keeps the sun's heat.

**Owner of each fact.** New `saving_house.py`: where the thermostat's house stands, and its one step. `ledger.MonthlyLedger` stores it. `hybrid_source.ran`: what the second heat source did in an interval. `optimizer.py`: the thermostat's rule, its target and hot water per step. `ledger.build_savings_row`: unchanged.

## Shape

```
plan step -> target, hot water, valve target, comfort_kw, steady_cop -> pending snapshot (has state, weather, command, source)
next cycle -> settled(kept house, pending, state now, longest, ran) -> baseline_kw, stored_kw_th, the house -> booked in one ledger call
```

1. **Kept is the gap:** per room, slab and space tank the degrees between the thermostat's house and the real one, the instant, and per room five sums (rule 5). In the ledger's own file, so house and money are saved together.
2. **The step.** The thermostat's house opens at the real opening state plus the gap. The model moves it under its own rule, and the real house as it was commanded: power, **written valve target and second heat source included**. Their difference is the new gap. What the model did not foresee, the surprise, happens to both houses, without being named, except by 3 to 5.
3. **A source's heat stays in the real house.** A detected fire: the whole surprise does (ruling of 4 November). A second heat source: the step is told of it, so no surprise arises.
4. **A window.** A room that loses over 0.3 K more in an interval than the model says, in a house warmer than the thermostat's, keeps that loss to itself until the two meet.
5. **A quick room.** How much more a room moves than the model says is one number per room: the slope of the surprise on the modelled change, forgotten over ten days, never below 0. The thermostat's room moves by the same factor.
6. **Booked:** the thermostat's draw plus hot water as today; and the real house's change of heat less the thermostat's. COP, price and calibration stay.
7. **Restarted, as the real house,** where there is none, after 2 h unsettled (`PAIR_MAX_H`), or with other stores. A restart books nothing.

Rules 4 and 5 are new: both take out of the shared surprise what follows from how warm the house was run. Without a gap both are 0, so a plain thermostat still reads 0.

| event or house | what happens |
|---|---|
| **second heat source, one zone or two** | `source` of the step, from the same snapshot its fuel is booked on; the thermostat's house has none |
| **its availability cannot be read** | the surprise stays in the real house, as with a fire; the month states no saving, as today (run: 8 hours unread, none stated), and the gap goes on right into the next one |
| source switched off, or the pump cooling | known: none |
| written valve | the commanded target moves the real house; hand-set and read valves as before |
| combi store | taps and charge are surprise in the one tank, shared; the thermostat's hot water is held by definition |
| restart of Home Assistant; data gap, pause | the gap is read back; the interval is not booked, as today |
| changed setting, away, boost | carried on; both cool and warm; the real house alone |
| space tank; wood tank | carried like a room; the thermostat's is empty |

**Removed:** the stored-heat walk of `_settlement_schedule`, most of `_settlement_tracks`, the month's `_thermostat_held_state`.

## Which part of the surprise is shared

The reviewer's house (air, slab, a slow wall the model lacks, people, windows), 30 days, every rule on the same house (`arms.py`, `rules.txt`). Largest off, low and high:

| rule | model itself | January: loss, mass, wall | pump gives 0.8 / 1.25 | April, windows | thermometer, 0.1 K noise |
|---|---|---|---|---|---|
| all shared (round 1) | 0 | -50 / **+119** | +16 / +93 | -1 / **+182** | 0 / +73 |
| rule 4 alone | 0 | -50 / +119 | +16 / +93 | -18 / +5 | -23 / +48 |
| **rules 4 and 5** | **0** | **-50 / +49** | **-38 / +62** | **-13 / +9** | **-30 / 0** |
| every loss in a warmer house its own | 0 | -73 / +42 | -30 / +40 | -79 / -1 | **-167** / 0 |
| in the ratio of the two houses' warmth to outdoors | 0 | -50 / +112 | +17 / +94 | +1 / +166 | 0 / +74 |
| the gap fades in a day | **-63** | -79 / +64 | -18 / +56 | -74 / +105 | -63 / +39 |
| shared as its day's mean | 0 | -48 / +78 | -3 / +74 | 0 / +39 | -37 / +20 |
| slope on the room's own warmth | 0 | -184 / +29 | -50 / +18 | -170 / -1 | -96 / +1 |

"Share only what does not depend on warmth", fitted straight (last row), reads people and sun as warmth. The cause of the January excess is **timing**: the kWh are right to 0.2 %, but a room quicker than its model hands the thermostat heat in the cheap hours and takes it back in the dear ones. Hence rule 5.
Rule 5 per room and never below 0: one number for a house, or a negative one, made two floors worse (+38 for +21).
The reviewer's arms on the product's own step (`reviewer.txt`): 239 shown for 166 is now 190; 121 for 76 is 67; April 28 for -40 is -46.

## The bound

**The rule errs high where the pump gives more heat than learned, or the room is much quicker than its model; otherwise near 0 or low. Highest seen: with the COP right 49 on a true January saving of 166 (5 % of the bill); with a pump that gives a quarter more than believed 62 on 125 (7 %). Lowest: -50 on 152; -199 on 1151 where the pump gives a fifth less.**
Sentence for `docs/dashboard-card.md`, after "can still be wrong": *"The saving is a comparison with a simulated house, not a measurement. In our tests it read up to a third too high in winter, and up to half too high where the heat pump gave a quarter more heat than the integration had learned; it can also read too low. A heat meter brings it closer."*

## Measured

Sixteen kinds of house, 30 days, a plan every half hour (`month.py`). The house loses 13 % less than the model knows; in July its windows open at 24.5 degrees.

| month | run by, night | bill | true saving | today, off | carried, off |
|---|---|---|---|---|---|
| January | plain, 21 / 19.5 | 2420 to 3575 | 0 | -434 to +198 / -498 to -306 | -1 to +39 / -1 to +21 |
| | by price, 21 / 19.5 | 1625 to 2862 | 13 to 1061 | -431 to +299 / -421 to -240 | -12 to +15 / -1 to +22 |
| April | plain, 21 / 19.5 | 260 to 635 | 0 | +12 to +58 / -286 to -95 | -5 to +1 / -1 to +3 |
| | by price, 21 / 19.5 | 247 to 368 | 2 to 280 | +21 to +61 / -238 to -74 | -12 to -3 / -5 to +8 |
| July | all four | 51 to 52 | 0 | +92 to +104 | -0.5 to 0 |

A plain thermostat reads at most 1.4 % of its bill, in July 0; the worst of all rows is 3.5 % (small pump behind a valve, April, 12).

| what the review asked for | off before | off now |
|---|---|---|
| gas, fixed schedule, 30 days, one zone / two | -976 / -1045 | +0.4 / -0.7 |
| gas, the solver's plan, 8 days, one / two | -182 / not run | -0.2 / +0.4 |
| **gas, the whole update cycle, a day, one / two** | **-26.1** / -32.9 | **+1.4 / -0.1** |
| written valve, 30 days, one / two | -23 / -23 | +0.4 / -0.6 |
| combi store, 30 days, by price, one / two (true 364 to 416); plain | not run | -0.1, +4.3 / -4.1, +0.6; -4.2 to +0.2 |
| the solver's plan, January, 8 days, two weathers (true 103, 100) | +21, +19 (today's row +5, +4) | +8, +5 |
| the same, April, windows at 23 (true 31) | -8 (today's row +5) | -7 |

Whole cycle with its solver, a day (`cycle/`; today, then carried): July, windows +2.60, 0.00; January as the model -13.56, +0.18; 500 l behind a valve -10.59, -0.30; loses 15 % more -15.20, -0.15; two floors behind a valve, 15 % more -10.20, -1.71; April as the model, +0.44; independent house, a January week, one zone -9.61, +2.06, **two floors -3.90, +5.90**.
Sixteen independent houses (`tests/house_plant.py`), five January days, run by price, true 61 to 82: today -44 to -16, carried +9 to +22; with the COP right -65 to -30 and -5 to +14. Plain thermostat: -1 to +2. The rest of it is the COP. Carry: R13-COP-LEARNER.
Away, pause, boost: 0.0 to -1.5 (`events.txt`). A restart every day: +2 to +6 a week. Cycles of 15 to 60 minutes: within 0.7. One step: 0.3 to 1.5 ms.

## Alternatives refused

- **Keep the temperatures, not the gap:** a wrong heat loss parts the houses, and a plain thermostat "saves". **Start from the real house at every plan:** a house heated ahead hides its saving. **The step inside the solve:** it books the plan, not what ran.
- **The source's booked kWh as free heat in the step** (the review's trial: +2.9, -1.8): it leaves out where on the valve's flow the source sits, and is missing wherever the fuel is. The snapshot names the source itself.
- **The open-window detector in place of 0.3 K:** it starts late and needs its own evidence; the two read within 26 a month of each other.
- **The room's mass corrected in the model:** only system identification sets it, and a changed model changes plans. Rule 5's number is the month's alone. Likewise a COP estimated here: the COP has its owner.

## On the day of the update

`REFERENCE_BASIS` 7 to 8, **one step for this group and R13-SEAM-OBJECTIVE, in one release**: whichever lands second leaves the 8 as it stands and adds its half of the comment; neither goes out alone. Open month and all before keep their two columns, badged "old basis", without a saving; the first whole month states one. v12.0.0 ignores the new key.

**Decided in the owner's place.** (1) Blank until the next month begins. (2) Comfort money stays R13-HONEST-SAVING's. (3) It ships with the bound above: in the month runs it is nearer the truth than today's row in every kind of house; today's row is nearer over the solver's eight days and on the two-floor independent week, by up to 2 a day, where two errors cancel. The sentence goes into the docs in the same pull request.

## Evidence plan

**Siblings:** `grep -rnE 'baseline_kw|stored_kw_th|SETTLEMENT_KEYS|settlement_step' custom_components/heatpump_optimizer/`: `scenario_savings.py` reads the restated `baseline_kw`, no change; `hybrid_source.settled_snapshot` still books the fuel.
**Failing first.** `tests/features_cycle.py`: **the second source, one zone and two, read, unread and off** (`harness/test_second_source.py`: 4 of 6 fail on round 1's prototype by 0.98 and 1.65 kWh in four hours, 6 pass now); the written valve; a restart keeps house and sums; 2 h unsettled restarts it; a fire's heat is not shared. `tests/features.py`: plain thermostat, three seasons, one zone, two, valve, wood tank, combi, three groups, within 1.5 % of the bill; model mass 11.5 for 3.5 within 5 %; windows at 22 in a house heated 2 K ahead not above the truth by more than 2 % of the bill. `tests/finite_boundary.py`: a broken stored house or sum starts anew and costs no month. `tests/entities.py`: an open month of basis 7 states nothing.
**Expectations that change,** read on round 1's prototype: `tests/features.py` 14, `tests/features_model.py` 2, `tests/features_surface.py` 1, `tests/entities.py` module map and three checks, `tests/doc_claims.py` one. Goldens 57 of 57 unmoved then; this round touches no plan. `tests/finite_boundary.py` passes now.
**Null controls:** the plain thermostat; the model as the house; an interval without a plan's target passes unchanged.
**Mutants:** the sign in the gap; the closing state for the foreseen one; the fire's arm; unread taken as off; the source dropped; the valve target dropped; 0.3 K; the meeting point; the floor at 0; the forgetting; the 2 h; the shape test; the hot-water term.
**Commits:** (1) failing tests; (2) `saving_house.py`, `hybrid_source.ran`, the snapshot's keys, the ledger's field and schema, the one call, basis 8; (3) the removal in `optimizer.py`; (4) docs with the sentence above, release note.
**Size M:** 237 lines added, 60 removed in seven files. `class_excess_loc` +6, `max_class_loc` +2, `coord_footprint` +2 (dS -0.0014) to be paid in `coordinator.py` and `ledger.py`; no raise asked.
**Hot files:** `ledger.py`, `store_schema.py`, `coordinator.py` after R13-HONEST-SAVING; `optimizer.py` in either order with R13-SEAM-OBJECTIVE.

**Open.** An open month scales "heat left in the house" up to a whole month, though it is the change of a level. Carry: R13-HONEST-SAVING.
**Not run.** A restart through the real store and a detected fire in the whole cycle. Carry: R13-SAVING-HOUSE (the failing tests above). Windows at cycles other than 30 minutes, where 0.3 K is a smaller or larger loss. Carry: R13-SAVING-HOUSE. The scoped gate, and the changed expectations on this round's prototype. Carry: R13-SAVING-HOUSE.
