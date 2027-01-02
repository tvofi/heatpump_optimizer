# R13-SAVING-HOUSE: the thermostat's house is carried on, not set back at every plan

Third round. Base `origin/main` 8cc5845e0b, merged into the prototype. After R13-HONEST-SAVING. Shares one step of the basis with R13-SEAM-OBJECTIVE (6f20c0ac05e1).
Prototype in its product shape: `design/r13-saving-house-wip` 0772de33aa943d1101219c2c327db666dbfd02e7. Scripts and outputs: `harness/` beside this note. SEK throughout; "off" is shown less true.

**The fault.** Every plan starts the thermostat's house as if it had always stood at the target now in force (`_thermostat_held_state`), and the month books that plan's first steps.

**Owner of each fact.** New `saving_house.py`: where the thermostat's house stands, and its one step. `ledger.MonthlyLedger` stores it, and `ledger.build_savings_row` withholds (rule 7). `hybrid_source.ran`: what the second heat source did in an interval. `optimizer.py`: the thermostat's rule, its target and hot water per step.

## Shape

```
plan step -> target, hot water, valve target, comfort_kw, steady_cop -> pending snapshot (has state, weather, rain, command, source)
next cycle -> settled(kept house, pending, state now, longest, ran) -> baseline_kw, stored_kw_th, heat unseen and given, the house -> booked in one ledger call
```

1. **Kept is the gap:** per room, slab and space tank the degrees between the thermostat's house and the real one, the instant, and per room nine sums (rules 4 and 5). In the ledger's own file, so house and money are saved together.
2. **The step.** The thermostat's house opens at the real opening state plus the gap. The model moves it under its own rule, and the real house as it was commanded, written valve target and second heat source included. Their difference is the new gap. What the model did not foresee, the surprise, happens to both houses, except by 3 to 5.
3. **A source's heat stays in the real house.** A detected fire: the whole surprise does (ruling of 4 November). A second heat source: the step is told of it.
4. **A window opened for warmth.** A room that loses over 0.3 K more in half an hour than the model says has a window open. Airing follows the clock: some minutes a day, however warm the room. A window opened for warmth follows the room: it is open whenever the room is that warm. So each room counts the intervals as warm as where its windows open on average, and those with one open. Over a quarter, the loss is the warmth's: the warmer house keeps it until the two meet. Else both houses lose it.
5. **A quick room.** How much more a room moves than the model says is one number per room: the slope of the surprise on the modelled change, never below 0. The thermostat's room moves by the same factor. Both records fade over ten days.
6. **Booked:** the thermostat's draw plus hot water as today; and the real house's change of heat less the thermostat's. COP, price and calibration stay.
7. **No saving is stated** for a month whose house lost over 15 % of the heat it was given in ways the model does not know. Which house lost it is then a guess that can be wrong by all of it.
8. **Restarted, as the real house,** where there is none, after 2 h unsettled (`PAIR_MAX_H`), or with other stores. A restart books nothing.

Without a gap rules 4 and 5 do nothing, so a plain thermostat still reads 0.

| event or house | what happens |
|---|---|
| second heat source, one zone or two | `source` of the step, from the snapshot its fuel is booked on; the thermostat's house has none |
| its availability cannot be read | the surprise stays in the real house; the month states no saving, as today |
| **rain** | a key beside the diagnosis's inputs, not among them (`diag["rain"]`): "unexplained" reads as today |
| **a fault in the step** | `saving_house.guarded`: the interval books no saving, its energy is booked |
| restart of Home Assistant; data gap, pause | the gap is read back; the interval is not booked, as today |
| changed setting, away, boost | carried on; both cool and warm; the real house alone |
| combi store; space tank; wood tank | taps and charge are shared surprise; carried like a room; the thermostat's is empty |

**Removed:** the stored-heat walk of `_settlement_schedule`, most of `_settlement_tracks`, the month's `_thermostat_held_state`.

## Which part of the surprise is shared

The reviewer's houses and more (`houses.txt`, 112 rows), 30 days, heated 1 or 2 K ahead by price, every rule on the same house, nothing withheld. Largest off, low / high:

| windows (true saving) | all shared | **rules 4 and 5** | round 2 | the trial: above 5 degrees | without rule 5 |
|---|---|---|---|---|---|
| plain thermostat (0) | 0 | **0** | 0 | 0 | 0 |
| airing 1 to 5 times a day, one zone (3 to 238) | -19 / +22 | **-19 / +22** | **-258** / +19 | **-114** / +22 | 0 / +88 |
| the same, two floors (95, 167) | +4 / +5 | **+4 / +5** | -90 / -69 | +4 / +5 | +4 / +81 |
| opened at 21.5 to 24 degrees, one zone (-110 to 199) | +12 / **+169** | **-7 / +39** | -7 / +39 | 0 / +85 | -46 / +87 |
| the same, two floors (-140 to 57) | +115 / +196 | **-18 / +78** | -18 / +72 | +109 / +186 | -18 / +78 |
| both habits in one house (39, -51) | +118 / +126 | **-59 / -30** | -70 / -59 | -18 / +52 | -130 / -30 |
| open every night, heated 2 K ahead (-157 to 113) | +33 / +201 | **+33 / +201** | +28 / +197 | +28 / +201 | +30 / +215 |

**Why not an outdoor limit.** At 5 degrees, airing in a mild coastal winter still reads -3 for 49, and January windows opened at 22 add 52 to 137. Outdoors says what a window costs, not why it was opened.
**Why a quarter.** Airing fills 2 to 18 % of the intervals that warm, windows opened for warmth 34 to 99 %. At cycles of 15 minutes the second falls to 24 to 31 %: the weakest spot. A fifth or a third read within 6 of a quarter in one zone at 30 minutes (`limit.txt`).
**The last row has no rule.** A window that holds the room at 21 all night takes the heat as it comes: no single large loss, and nothing to tell it from a poor wall. No third rule is added; rule 7 withholds 16 of its 18 rows.

## The bound

Every row, off on the true saving, share of the bill:

| stated | too high | too low |
|---|---|---|
| a month; windows shut, airing or for warmth; pump as learned | +49 on 166 (5 %), +47 on 57 (3 %); a tank that carries the day +44 on 70 (6 %) | -14 on 201 (1 %); April, small pump behind a valve, -12 (4 %) |
| a month; the pump gives a quarter or a fifth more or less | +62 on 125 (7 %), +160 on 926 (8 %) | -38 on 223 (3 %); -199 on 1151 (9 %), which rule 7 should withhold |
| **January, windows open every night, heated ahead into them** | **+201 on 111 (13 %)** | -19 on 236 (1 %) |
| a week, the solver's plan | **two floors, independent house: +41 on 205 (30 %)**; one floor +14 on 200 (14 %) | **two floors, windows at 22: -80 on 130 (44 %)**; windows open at night, April -34 on 60 (30 %), May -23 on 33 (60 %) |

The solver's lows are windows the warmer thermostat's house would have opened: nobody saw them.
**None stated** (rule 7): July; windows open every night from March to October in a house heated 2 K ahead; most of April's windows opened for warmth; a house that loses a quarter more than learned, until it is learned. Airing up to three times a day loses at most 11 % unseen and keeps its saving. Five times, three times twenty minutes, or twice in a house with a 750 l tank run hot, loses 17 to 21 % and states none, though it was right within 23. Without rule 7 the worst is +137 on -122 (47 %).
Sentence for `docs/dashboard-card.md`, after "can still be wrong": *"The saving is a comparison with a simulated house, not a measurement. Over a month it was within 5 % of the bill in most of our test houses, and within 8 % where the heat pump gave clearly more or less heat than the integration had learned. In a January house heated ahead while its windows stood open every night, it showed 200 kr too much, 13 % of the bill. Over a single week it was up to a third of the bill too high and close to half too low, and in May more. A month in which over 15 % of the heat was lost in ways the integration cannot explain states no saving. A heat meter brings it closer."*

## Measured

Sixteen kinds of house, 30 days, a plan every half hour (`month.py`), losing 13 % less than the model knows; in July windows open at 24.5 degrees.

| month | run by, night 21 / 19.5 | bill | true saving | today, off | carried, off |
|---|---|---|---|---|---|
| January | plain | 2420 to 3575 | 0 | -434 to +198 / -498 to -306 | -1 to +39 / -1 to +21 |
| | by price | 1625 to 2862 | 13 to 1061 | -431 to +299 / -421 to -240 | -12 to +15 / -1 to +22 |
| April | plain | 260 to 635 | 0 | +12 to +58 / -286 to -95 | -5 to +1 / -1 to +3 |
| | by price | 247 to 368 | 2 to 280 | +21 to +61 / -238 to -74 | -12 to -3 / -5 to +8 |
| July | all four | 51 to 52 | 0 | +92 to +104 | -0.5 to 0 |

| the solver's plan, January, 8 days | true | today, off | round 2, off | now, off |
|---|---|---|---|---|
| **airing at 7 and 21, floor 19 / 20.5 / 21** | 114 / 84 / 55 | -19 / -18 / -17 | **-9 / -13 / -18** | **+1 / +5 / +3** |
| no airing, two weathers | 103, 100 | +5, +4 | +8, +5 | +8, +5 |

As in round 2, run again: gas and written valve, one zone and two, 30 days and the solver's 8, -0.7 to +0.5; combi store -4 to +4 on 364 to 416. Whole update cycle, a day (`cycle/`): gas +1.40 / -0.08; July 0.00; January as the model +0.18; valve -0.30; two floors, valve, 15 % leakier -1.71; the independent house's week +2.06, two floors +5.90 (today -3.90). Sixteen independent houses, five days, true 61 to 82: today -44 to -16, carried +9 to +22; with the COP right -5 to +14. Carry: R13-COP-LEARNER.
Away, pause, boost: 0.0 to -1.5. The house thrown away every day: +10, +21 in 15 days. Cycles of 15 and 60 minutes: within 1.8. A step: 0.4 to 1.4 ms.

## Alternatives refused

- **Keep the temperatures, not the gap:** a wrong heat loss parts the houses, and a plain thermostat "saves". **Start from the real house at every plan:** a house heated ahead hides its saving.
- **The whole loss to the warmer house, not only until they meet:** a plain thermostat with windows at 22 reads -8, the house with both habits -120. **Six more forms of sharing** (`rules.txt`, round 2): all worse.
- **No saving in mild months** instead of rule 7: open nights mislead as much in October, and April's true savings of up to 280 would be hidden.

## On the day of the update

`REFERENCE_BASIS` 7 to 8, **one step for this group and R13-SEAM-OBJECTIVE, in one release**: whichever lands second leaves the 8 as it stands and adds its half of the comment; neither goes out alone. v12.0.0 ignores the new key.
**What a person sees:** the open month and all before keep their two columns, badged "old basis", without a saving, so up to a month with none. The first whole month states one, and it can differ from what they were used to by hundreds (the January rows above), most where the night is cooler. A withheld month says "the house lost heat the integration cannot explain". The release note says all three.
**Decided in the owner's place.** (1) Blank until the next month begins. (2) Comfort money stays R13-HONEST-SAVING's. (3) Rule 7 hides some savings that were right. (4) It ships with the bound above. Over a month today's row is clearly nearer only for two floors opened at 23 (+9, now +47) and January nights open (+46, now +201); over the solver's eight days without airing and the two-floor independent week by up to 2 a day.

## Evidence plan

**Siblings:** `grep -rnE 'baseline_kw|stored_kw_th|SETTLEMENT_KEYS|settlement_step|below_meter_floor' custom_components/heatpump_optimizer/`: `scenario_savings.py` no change; `hybrid_source.settled_snapshot` still books the fuel; `notifier.py` and the card's six languages gain `heat_unseen` beside `below_meter_floor` (not in the prototype).
**Failing first.** `tests/features_cycle.py`: **airing at 7 and 21, one zone and two** (`harness/test_airing.py`: round 2's prototype is red by 67 and 66, now +5 and +4; windows for warmth beside it); the second source (`harness/test_second_source.py`); **a raising step books the energy and no saving, and the diagnosis gets no rain** (`harness/test_guard.py`); the written valve; a restart keeps house and sums; 2 h unsettled restarts it; a fire's heat is not shared. `tests/features.py`: plain thermostat, three seasons, every kind of house, within 1.5 % of the bill; windows at 22 in a house heated 2 K ahead within 5 %; 14 and 16 % unseen on either side of rule 7. `tests/finite_boundary.py`: a broken stored house or sum costs no month. `tests/entities.py`: a month of basis 7 states nothing.
**Run on this prototype:** `tests/features_cycle.py`, `tests/finite_boundary.py` and `tests/doc_claims.py` pass. Expectations to change: `tests/features.py` 3 and `tests/features_surface.py` 1 (basis 7, the settled keys); `tests/features_model.py` stops where it reads `_settlement_schedule`'s `stored_kw_th`, now gone (the rest of it not run); `tests/entities.py` 4, all the new file in module map and closures. Goldens 57 of 57 unmoved in round 1; no plan touched since.
**Null controls:** the plain thermostat; the model as the house; an interval without a plan's target.
**Mutants:** the gap's sign; closing for foreseen state; the fire's arm; unread as off; source or valve target dropped; 0.3 K and its half hour; the quarter; the meeting point; the floor at 0; the fading; the 2 h; the shape test; the hot water; 15 %; the guard.
**Commits:** (1) failing tests; (2) the step, its snapshot keys, the ledger and schema, rule 7, the guarded call, basis 8; (3) the removal in `optimizer.py`; (4) card, docs, release note.
**Size M:** 290 lines added, 63 removed in seven files, the card's strings to come. `tests/structure.py`: `class_excess_loc` +9 and `max_class_loc` +2, to be paid in `coordinator.py` and `ledger.py`; no raise asked.
**Hot files:** `ledger.py`, `store_schema.py`, `coordinator.py` after R13-HONEST-SAVING; `optimizer.py` in either order with R13-SEAM-OBJECTIVE.

**Open.** An open month scales "heat left in the house" up to a whole month, though it is the change of a level. Carry: R13-HONEST-SAVING.
**Not run.** A restart through the real store and a detected fire in the whole cycle; the scoped gate and the archscore on this prototype. Carry: R13-SAVING-HOUSE.
