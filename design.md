# R13-SAVING-HOUSE: the thermostat's house is carried on, not set back at every plan

Base `origin/main` 33fe6194ce. After R13-HONEST-SAVING (read at e1557ff729: the parts of the row) and R13-SEAM-OBJECTIVE (read at 79231c5831: the plan's own forecast of the thermostat).
Prototype in its product shape: `design/r13-saving-house-wip`. Scripts and outputs: `harness/` beside this note.

**The fault.** Every plan starts the thermostat's house as if it had always stood at the target now in force (`_thermostat_held_state`), and the month books that plan's first steps. So the thermostat never pays for the morning after a cooler night and never keeps the sun's heat. Heat the model expects and the house does not keep is booked anew by each plan.

**Owner of each fact.** New `saving_house.py`: where the thermostat's house stands, and its one step. `ledger.MonthlyLedger`: keeps, writes and stores it. `optimizer.py`: the thermostat's rule (`_compute_baseline_power`, unchanged), its target and hot water per step. `ledger.build_savings_row`: unchanged.

## Shape

```
plan step -> its target, its hot water, comfort_kw, steady_cop -> pending snapshot (which has state, weather and command already)
next cycle -> settled(kept house, pending, state now) -> baseline_kw, stored_kw_th, the house -> booked in one ledger call
```

1. **Kept is the gap, not the temperatures:** per store (rooms, slabs, zone groups, space tank) the degrees between the thermostat's house and the real one, and the instant. Two stored fields in the ledger's own file, so the house and the money are always saved together.
2. **The step.** The thermostat's house opens at the real opening state plus the gap. Over the interval that passed, the model moves it under its own rule and the real house at the commanded power; their difference is the new gap. So what the model did not foresee (a window, guests, a wrong heat loss) happens to both, without being named.
3. **Booked:** the thermostat's draw in that step plus hot water as today; and the measured change of the real house's heat less the change of the thermostat's. Over a month the second sums to the change of the gap. COP, price and calibration to the meter stay.
4. **Restarted, as the real house, for three reasons only:** there is none; more went unsettled than one interval may last (`PAIR_MAX_H`, 2 h, the settlement's own limit); other stores (the number of zone groups). A restart books nothing: each interval's books close with it.
5. **One exception.** While a fire is detected, the surprise is the fire's and stays in the real house: the thermostat's house has no wood by ruling.

| event | what happens |
|---|---|
| restart of Home Assistant | the gap is read back; the interval it falls in is not booked, as today |
| gap in the data, pause, a mode without a plan | nothing booked, as today; restarted after 2 h |
| changed setting or learned value | carried on: a gap in degrees holds in any house; the thermostat follows the new target and pays for it |
| away | both houses cool down and both warm up again |
| boost | the real house alone |
| hot water, combi tank | the thermostat's is held at its set-point by definition: nothing to carry |
| space tank, any valve; wood tank | carried like a room; the thermostat's wood tank is empty |

**Removed:** the stored-heat walk of `_settlement_schedule`, most of `_settlement_tracks`, and the month's use of `_thermostat_held_state`, which stays for the plan's forecast.

## Measured

Thirty days without a solve, a plan every half hour, weather that changes by the day (`month.py`). The house loses 13 % less than the model knows; in July its windows open at 24.5 degrees. Truth: the same house simulated on its own under the plain thermostat. SEK off the truth, over the kinds of house:

| month | run by, night | bill | true saving | today | carried on |
|---|---|---|---|---|---|
| January | plain thermostat, 21 | 2420 to 3253 | 0 | -434 to +198 | -1 to +24 |
| | plain, 19.5 | 2584 to 3575 | 0 | -498 to -306 | -3 to +14 |
| | shifted by price, 21 | 1625 to 2774 | 18 to 905 | -431 to +299 | -12 to +17 |
| | shifted, 19.5 | 1947 to 2862 | 13 to 1061 | -421 to -240 | -1 to +19 |
| April | plain, 21 / 19.5 | 260 to 635 | 0 | +12 to +58 / -286 to -95 | -5 to +3 |
| | shifted, 21 / 19.5 | 247 to 368 | 2 to 280 | +21 to +61 / -238 to -74 | -12 to +8 |
| July | all four | 51 to 52 | 0 | +92 to +104 | -0.6 to 0 |

Sixteen kinds: one zone, two zones, three groups; no tank, 500 l, every valve mode, wood tank, direct slab, small pump. **A plain thermostat reads at most 0.8 % of its bill in January, 0 in July, 1.3 % in April.** The largest miss of a shifted house is 3.6 % of its bill (small pump behind a valve, April: 12 SEK).

Through the whole update cycle with its solver (`cycle_loop.py`, outputs in `harness/cycle/`), SEK a day off the truth:

| house | today | carried on |
|---|---|---|
| July, windows open, with / without a room thermometer | +2.60 / +2.72 | 0.00 / 0.00 |
| January 1.5 degrees, as the model; 500 l behind a valve | -13.56; -10.59 | +0.18; -0.27 |
| the same, loses 15 % more; two floors, 750 l behind a valve | -15.20; -10.20 | -0.10; -0.78 |
| loses 13 % less, no room thermometer (nothing can show it) | -8.38 | +4.65 |
| April, as the model; two floors, loses 15 % more | -8.23; -7.52 | +0.34; -0.09 |
| independent house (`tests/house_plant.py`), one zone, a January week | -9.61 | +2.02 |
| **the same, two floors** | **-3.90** | **+6.72** |
| the same, one zone, two days of July | +2.96 | +0.01 |

**The limit.** The two-floor independent house reads further off than today. Its pump gives about a quarter more heat per kWh than the model believes, and no heat meter taught it; today two errors partly cancel there. Four such houses of each of four kinds, a January of five days, shifted by price (`independent.py`; true saving 61 to 82 SEK):

| | today | carried on |
|---|---|---|
| as drawn | -44 to -16 | +9 to +25 |
| the same, the model's COP right, all else up to 15 % off | -65 to -30 | -4 to +14 |
| plain thermostat, both | -75 to -33 | -1 to +2 |

What is left is the COP, which the COP learner owns; the month reads whatever it has learned. Carry: R13-COP-LEARNER.

One zone, January, ten days: away four days, a day's pause, a three-hour boost: 0.0 to -1.5 (today -15 to -132; `events.txt`). A restart every day costs +2 to +6 on 237 to 251 a week (`restart.txt`). Cycles of 15 to 60 minutes: within 0.7. The step takes 0.3 to 1.4 ms (`cost.txt`), on a scratch model, as the live one may be in a solve.

## Alternatives refused

- **Keep the temperatures.** That house lives in the model and the real one in the world: a wrong heat loss parts them, and a plain thermostat "saves".
- **The tank's surprise for the real house alone.** Tried: a plain thermostat behind a valve then reads up to 132 a month; with one rule for all stores 4 at most.
- **Start from the real house at every plan.** A house heated ahead of the dear hours hides its saving.
- **The live review's small cure.** Takes the sun out, leaves the morning unpaid.
- **The step inside the solve.** It books what was planned: a boost, a re-plan in mid-interval and a restored plan each need a case.
- **The plan's forecast too.** It settles its own start and end, and R13-SEAM-OBJECTIVE owns it.
- **A COP estimated here from the surprise.** A second owner of the COP.
- **The open month's lines begun anew at the update.** Part of a month under a month's name.

## On the day of the update

`REFERENCE_BASIS` 7 to 8. By the rule in `docs/dashboard-card.md` the open month and all before keep their two columns, are badged "old basis" and state no saving; the first whole month does. Nothing is summed across the two; the texts exist in all six languages. One bump serves R13-SEAM-OBJECTIVE too if both ship together. v12.0.0 ignores the new key.

**Decided in the owner's place.** (1) Blank until the next month begins, by that standing rule; a release near a month's end keeps it short. (2) A detected fire's heat is never shared (ruling of 4 November). (3) Comfort money stays measured against the target: R13-HONEST-SAVING owns it, and its bound reads 0 for a plain thermostat. (4) The COP limit above ships with the change: over the four draws each of the four kinds is on average at least as near the truth as today, and today's small miss in the week above rests on two errors.

## Evidence plan

**Siblings:** `grep -rnE 'baseline_kw|stored_kw_th|SETTLEMENT_KEYS' custom_components/heatpump_optimizer/`: `scenario_savings.py` reads the restated `baseline_kw` and needs no change. `reference_day` already starts its second day where the first ended.
**Failing first:** `tests/features.py` (plain thermostat, night 21 and 19.5, three seasons, one zone, two zones, valve, wood tank, three groups: within 1.5 % of the bill; shifted house within 4 %); `tests/features_cycle.py` (restart keeps the house, 2 h unsettled restarts it, a boost's power is in the step, a fire's heat is not shared); `tests/finite_boundary.py` (a broken stored house starts anew and costs no month); `tests/entities.py` (an open month of basis 7 states nothing after the update).
**Expectations that change,** read on the prototype: `tests/features.py` 14 of 6453 (basis 7, the removed walk, the key list), `tests/features_model.py` 2 of 1227 (the removed walk), `tests/features_surface.py` 1 of 1479 (basis 7), `tests/entities.py` the module map and three checks that classify the new file, `tests/doc_claims.py` a docstring over 40 words. `tests/features_cycle.py`, `tests/features_plan.py`, `tests/finite_boundary.py` pass. **Goldens:** 57 of 57 scenarios do not move (`tests/golden.py`, drift against `origin/main`), so nothing is claimed: no plan, cost or forecast changes.
**Null controls:** `month.py --ctl plain`; a pending interval without a plan's target passes through unchanged.
**Mutants:** the sign in the gap; the closing state for the foreseen one; the fire's arm; the 2 h; the shape test; the empty wood tank; the hours in the rate; the hot-water term.
**Commits:** (1) failing tests; (2) `saving_house.py`, the plan step's keys, the ledger's field and schema, the one call, basis 8; (3) the removal in `optimizer.py`; (4) `docs/dashboard-card.md`, `docs/how-it-works.md`, `docs/architecture.md`, release note.
**Size M:** 161 lines added, 60 removed in six files. `class_excess_loc` +6, `max_class_loc` +2 and the score's `coord_footprint` +2 (dS -0.0014) are paid in `coordinator.py` and `ledger.py`; no raise asked.
**Hot files:** `ledger.py`, `store_schema.py`, `coordinator.py` after R13-HONEST-SAVING; `optimizer.py` in either order with R13-SEAM-OBJECTIVE.

**Found beside it, not built.** An open month scales "heat left in the house" up to a whole month, though it is the change of a level (`build_savings_row`). Carry: R13-HONEST-SAVING.

**Not run:** a restart through the real store, a detected fire, gas beside the pump and zone groups in the whole cycle (groups in `month.py` only); the scoped gate; `tests/entities.py` to its end.
