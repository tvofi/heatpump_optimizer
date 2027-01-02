# Design: R13-HYBRID-SOURCE, one answer to "does the other source make the hot water now"

Base: `ec1084575a6c` (head of `handoff-wip/r13-hot-water-step-wip`). Group entry: `plan/r13`, ADR-R13-005. R13-SEAM-STEP-PASS has no branch yet: section 7
says what to re-read. `spike/` holds the prototype, its probes and their output; it never merges. Carries: none.
Findings: #5164 (D17-s1-01), #5170 (D8-s1-03). Both reproduce on the base. Today the option reaches the learners' freeze and the drawing of the system alone: planner, arbiter and comparison never read it.

## 1. Who owns which fact

| fact | owner | who reads it |
|---|---|---|
| the source makes the hot water now, and if not, why | `hybrid_source.py`, in its `Observed` record, written once a cycle | the solve's parameters, the pump arbiter, the set-point advisor, the payload |
| the season switch's reading, why the source is not there, its price | the same record, the same write | the forecast of the solve and of the what-if |
| the tank is too cold for the tap | `store_short_of_tap` in `thermal_model.py`, as today | the answer above, the peak guard, the outage hold |
| the learners may not read the tank as the pump's work | `freeze_fields` in `hybrid_source.py`, unchanged: it asks whether the source MAY heat the tank, a wider question | the learners |
| the disinfection cycle | `legionella.py`, unchanged: the pump's, also while the source holds the tank; a tank the source itself brings to the temperature counts, as today | planner, arbiter |
| how warm the wood tank is, for the advice | its two probes, through `wood_mean_temperature` in `external_heat.py` | `wood_fuel.py` |
| the wood tank the solve models | `state.wood_tank_temperature`, unchanged, on the two-tank layout only | the solve |

One seam, hot water. The arbiter and the solve are readers.

## 2. Shape

1. **The answer**, a pure function (`cycle_fields`) of the record before, the configuration and the cycle's readings. Yes when all hold: the option is on and the source is offered; it
   is available by today's rule; the house has a hot-water tank of its own whose sensor reads; the tank is at or above the hot-water minimum; it is not handed back. Else No with one
   code: `not_asked`, `no_hot_water`, today's availability codes, `shared_tank`, `tank_unread`, `tank_short`, `pump_heats`, `handed_back`. The coordinator stores the result in the one statement that
   stores the season switch's reading today; no new function is handed the coordinator.
2. **Hand-back.** The tank is the pump's from the next solve on, with today's whole plan, when it reads more than 3 K below the minimum, or below it twice in a row, or when the pump is seen
   charging it unasked (no boost, pinned hour, due cycle or planned step: `pump_heats`). One shallower short reading is a dip: a burner needs minutes to start. The source is trusted again when the
   tank, charged by the pump since, has cooled, turned above the minimum and risen 3 K with no hot water from the pump since the reading before; a charge while the tank is unread starts that over. A
   season switch that reads off and on forgets it, one whose entity drops out does not. In memory only: after a restart the source is trusted until the tank falls short once.
3. **One application.** `_solve_hubs` in `coordinator.py` adds `HELD_TANK` to the solve's parameters on Yes: no use, no learned target or margin, no standing loss; in a dip that one solve takes the reading as its minimum. The planner, the
   tank curve, the what-if and the comparison without the optimizer (no hot water on either side) follow from that one line. A due disinfection cycle is still planned.
4. **The arbiter** gets the answer as `ArbiterInputs.source_heats_tank` and reads it in the two places where it decides beside the plan. `_idle_row`: an idle step holds the tank's
   set-point at its gate; today it writes the full set-point, and a pump without a supply switch then starts on its own thermostat. `_sweep_tank_cold`: a flow sweep does not stop for that tank.
5. **Shown** while the option is on: `makes_hot_water` and `hot_water_reason` on the source's sensor, and one log line a change. `_dhw_setpoint_sweep` gives no advice on Yes.
6. **The wood advisor** is handed its probes' mean instead of the thermal state, and says it waits for the tank when none reads.

```mermaid
sequenceDiagram
  coordinator->>hybrid_source: cycle_fields (season switch, price, tank, pump's charge)
  hybrid_source->>coordinator: Observed: Yes, or No with a reason
  coordinator->>coordinator: _solve_hubs adds its tank_fields to the parameters
  pump_arbiter->>coordinator: arbiter_inputs, with the same answer
```

Rules added, each with its general reason and its ablation (sources weak, out, back and low of section 4). **The need is the minimum at every hour**: the simpler rule, and the plan then has
until the next use window to heat in cheap hours; asked only inside the windows, the shortfall is the same and low takes 0.04 kWh a day more. **Proof above the minimum**: a source whose
thermostat starts below the minimum cannot hold it, so a rise from there proves nothing; without it low goes from 1.18 to 2.11 K h. **3 K**: over a probe's settling after a draw, under a
thermostat's band; 1.5 and 6 K give the same shortfall. **A dip** (`spike/lag.py`, burner
with minutes to start, read every half hour, 30 days): see the second table of section 4.

Invariants: with the option off, or any No, solve, rows and payload are today's bits (the two new keys aside); no setting, service or store key changes; the season switch alone plans and writes nothing.

## 3. What goes

`_reading_reason`, a second copy of `_reason` in `hybrid_source.py`; the second and third reading of the season switch and its price (`forecast` takes the record, in `_solve_record` and in the
what-if); the no-use literal in `away.py`, now one constant beside `store_short_of_tap`; parameter `current_state` of `wood_fuel_from_parts`; the option's text that the source heats the water whenever it is available.

## 4. Measured on the prototype

| finding, its own harness | base | new |
|---|---|---|
| #5164, pump's hot water a day at tank 45, 50, 54 C, kWh | 5.21, 4.64, 4.10 | 0, 0, 0 |
| same, tank 41 C (the finding's main arm) and 35 C | 5.58, 6.16 | 5.58, 6.16 |
| same, option off; source unavailable | 5.58; 5.52 | 5.58; 5.52 |
| #5170, one house: wood layouts of four that read "none" with both probes at 24 C | 3 | 0 |

The finding's main arm holds the tank at 41 C, under its 45 C minimum, so it stays the pump's by the brief; the harness's own arms above the minimum are the ones that move.

Driven tank (`spike/handback.py`), 48 h, figures per day. Thermostat 50 to 60 C, 12 kW; weak: 48 to 56, 3 kW; low: 42 to 55; out: stops at hour 4; back: returns at hour 28.

| source | pump kWh: today, design | K h under 45 C in the use windows: today, design | the same with: no memory; finish the charge; any rise |
|---|---|---|---|
| ok | 0.64, 0 | 0, 0 | 0; 0; 0 |
| weak | 2.42, 0 | 0.60, 0.13 | 0.13; 0.13; 0.13 |
| out | 4.50, 4.49 | 3.86, 2.71 | 6.90; 4.78; 4.27 |
| back | 2.86, 2.50 | 0.41, 1.48 | 2.71; 1.24; 0.82 |
| low | 3.15, 2.19 | 0.78, 1.04 | 1.00; 1.36; 2.11 |

Burner with minutes to start: share of time trusted, pump kWh a day, K h a day under the minimum in the windows, when the tank is handed back on

| source | the first short reading | the second in a row | the design |
|---|---|---|---|
| 46 to 55 C, 12 kW, 10 min | 0.49, 2.05, 0.56 | 1.00, 0, 0.97 | 0.81, 0.79, 0.82 |
| 48 to 56 C, 3 kW, 5 min | 0.70, 1.07, 0.39 | 0.91, 0.27, 0.90 | 0.87, 0.45, 0.70 |
| 50 to 60 C, 12 kW, 10 min | 0.89, 0.19, 0.07 | 1.00, 0, 0.10 | 1.00, 0.01, 0.09 |
| 45 to 50 C, 12 kW, 5 min | 0.01, 6.61, 0.06 | 0.18, 5.48, 0.23 | 0.12, 5.90, 0.16 |
| dead from day 2, K h over the 30 days | 8.7 | 13.8 | 9.9 |

- The design column is the rule of section 2. The last column, the ablations of section 2, the coordinator's track below and the kind of house with its tank at 44 C (now the source's for one reading more) were measured with the rule before the live review, which handed back on the first short reading; its column read weak 0.30, 0.13; out 4.39, 4.27; back 2.60, 0.82; low 3.00, 1.18. One draw of use: what out and back lose moves with the hour of the hand-back.
- What is left over today is one fall below the minimum, once: back 2.1 K h, low 0.5, out none (before the review 0.8 each).
- **A late burner with the real planner** (heat from the next quarter on; today, first short reading, design). 48 to 56 C, 3 kW: 2.81, 1.45, 0.30 kWh and 2.20, 1.14, 0.89 K h a day. 45 to 50 C, 12 kW: 2.95, 2.86, 1.93 kWh and 1.54, 1.83, 2.29 K h. 50 to 60 C: 0.04 kWh and 0.01 K h with both rules. Only the burner that starts at the minimum itself leaves the windows colder than today while it is trusted: open, section 8.
- **The real coordinator** (`spike/track.py`), half-hour cycles, tank 52, 47, 44 C: 0, 0, 5.59 kWh planned (today 4.35, 5.22, 5.59), then today's plan and comparison to the digit until the tank, cooled to 50, reads 54 with no charge: 0 again.
- **A due cycle and a pinned hour** (`spike/due.py`), tank 50 C: held, the plan is the cycle alone, 1.14 kWh in the first two steps, tank 60 C; an hour pinned on by hand, 0.36 kWh in that hour; neither, 0 kWh.
- **Idle step** (`spike/idle.py`), tank 52 C held, three modes with and without a supply switch: today the full 55 C in four of six, all three without the switch; now the 30 C gate in six. Option off or source unavailable: same rows.
- **24 kinds of house** (`spike/kinds.py`, digest of the whole payload). 11 that answer No are the same at both ends: option off, no second source, season switch off or unavailable, no tank sensor, tank at 44 C, both combi layouts, no valve, two tanks, no hot water. 10 that answer Yes plan 0 kWh: one and two zones, no season switch, no cost, no room sensor, a mode select, tank at 45.5 C, Comfort, Economy, Off (there only the published plan moves, not what the pump is written). The comparison is then that of the same house without hot water, 24.93 against 29.54 SEK.
- **Score** dS 0.0000, no row rises; every row of `tests/structure.py` is within its budget; both are of the shape before the live review. After it one function crossed the two complexity rows and is split in four (`cycle_fields` 9); the whole table was run again and is within its budget, the score was not. The first shape was not: three functions handed the coordinator raised `coord_footprint` from 2076 to 2099, and a forecast that took the reading instead of the record put the class two lines over.

## 5. Refused

- **`dhw_enabled` off for the solve** (the finding's perturbation): it also drops the minimum, the disinfection cycle and the tank's curve.
- **Blocking hot water like a mode that cannot make it** (`dhw_blocked`): it zeroes the due cycle as well and reports a tank nobody can heat.
- **The two-hour suppression of `external_heat_active`**: it moves the charge, it does not take it away, and the comparison keeps its cost.
- **Believing the season switch**: a boiler that is out leaves the tank cold. **No memory, finishing the charge, any rise**: the table's last column.
- **Handing back 1.5 or 3 K above the minimum**: out, back and low keep their one fall, one draw takes the tank through the margin; weak loses its last 0.13 K h for 0.24 kWh a day more.
- **Lowering only the minimum**: draws and standing loss stay in the plan, so it still charges in cheap hours, and the comparison still claims a saving.
- **Leaving the hot water in the comparison**, as the ruling of 4 November does for the wood coil: there the saving pays for the wood; the source's fuel for hot water is booked nowhere, so its whole cost would read as money saved.
- **Filling `state.wood_tank_temperature` on every wood house**: the solve would count that heat twice, once as free heat and once as a store.
- **Storing the hand-back record**: it saves one fall to the minimum a restart and costs a store key and a migration.

## 6. Sites and setups

`grep -rnE "OWNS_DHW|owns_dhw"` and `grep -rn "wood_tank_temperature"` over the package. Covered: the sites above. Left: `topology.py` (draws the setting), `learning_freeze.py` (the wider question), all readers of the modelled wood tank.

| kind of house | behaviour |
|---|---|
| option off, no second source, no hot water, two tanks or no valve (not offered) | same bits |
| one or two zones, own tank, tank read, source available, with or without a room sensor | the source's while the tank is at its minimum |
| no tank sensor, or a stale one; season switch off, unavailable, unknown | the pump's, same bits |
| no season switch mapped | always available; the tank decides |
| fuse advisor on a held tank | skipped, as for a mode that makes no hot water: a horizon without it says nothing about a smaller main fuse |
| combi tank | the option takes no duty: one store holds room heat and hot water |
| no cost given | no space heat is planned from the source; the hot water answer holds |
| no supply switch | the gate of shape 4 |
| pump not steered (duty off or observe), or with no hot-water set-point and no mode to write | the source's until the pump is seen charging the tank by itself, then the pump's with today's plan and cost; the option's text says to set its thermostat below the source's |
| Off; Comfort, Boost | the pump gets its tank back at the set-point, as today |
| a boost, a pinned hour, a due cycle, a wish (R13-HOT-WATER-WISH) above the tank | the pump charges, as today |

## 7. Evidence, commits, order

**#5170 ships first, alone**, from `main`: `wood_fuel.py`, one call in `coordinator.py`, one method in `sensor.py`; no group below it is needed and the overlap in `coordinator.py` is admitted in the roster. Its prototype scores 0 against main.
1. `tests/features.py`: the advisor of a wood house without the two-tank layout, probes at 24 C, gives advice. Today's check passes only because its stand-in holds a modelled wood tank on such a house, which the coordinator clears. Then the parameter.
2. `tests/wood_advisor.py`: with no probe reading the sensor is unavailable and waits for `wood_tank`. Null: two tanks, same advice.

**#5164**, every commit green alone, every new test red on the base:
1. `tests/features_model.py`: a cooling rate of exactly 0 loses nothing (today clipped to 0.05); null: 0.05 and above, same bits; form, service, learner and store all hold 0.05 to 3. Then the constant shared with `away.py`.
2. `tests/features_model.py`: the answer's table, one row a code; the hand-back as the tracks of readings in `spike/answers.py`. Pure, no solve. `duty_switch.note_charge`, which runs on every pass, raises a flag on its record, with whether the published step asked for the charge (none published yet: nothing is unasked); the solve clears it when it has read it; test: a charge that starts and ends between two readings. With it the copy and the extra readings of section 3 go.
3. `tests/features_dhw.py`: a solve with the tank at 50 C has no hot water and a comparison without any; at 44 C today's plan; a due cycle is planned in both. Then the two lines in `_solve_record` and `_solve_hubs`, and the clause that skips the fuse advisor on a held tank, with its test.
4. `tests/features_actuation.py`: the idle row without a supply switch, and the sweep. Then the two readers.
5. The payload keys, the codes as translated states (`state_attributes` in `strings.json` and six languages), README's table of these entities, `docs/configuration.md`, `tests/golden/config_flow.json` and the option's text with its six translations: "On when the source, not the heat pump, keeps the hot-water tank warm. The plan then has the pump heat the tank only while its sensor reads below the hot-water minimum, and for the disinfection cycle. It needs that sensor. Let the source start at least 3 K above that minimum. A pump this integration does not steer heats by its own thermostat: set that below the source's."

No plan golden moves, none has the option on, so both claim files stay as they are. Mutation targets: each clause of the answer, the two clauses of the hand-back, both arbiter reads.

Order: after R13-HOT-WATER-STEP and R13-SEAM-STEP-PASS, last in `sensor.py`, before R13-NZONE-ACTUATION in `coordinator.py` and `pump_arbiter.py`. `dhw_planner.py`, `optimizer.py` and `topology.py` stay untouched.
Needed from the groups beside it:
- R13-SEAM-STEP-PASS: the answer is a live reading, so it stays on the pass's inputs, not in the record of what the house can do. Read every minute, a dip lasts a quarter of an hour. A charge between two readings is this group's own fact (commit 2); the prototype asks only whether one runs now.
- R13-SEAM-READINGS and R13-STEP-INPUT: `cycle_fields` takes the cycle's own tank and season-switch readings, after the pump's signals are read and before the solve, also in a cycle that does not solve; the prototype calls it at the head of `_solve_record`.
- R13-SOLVE-INPUTS: `SolveReadings.source_reading` is then `Observed.reading`. R13-HONEST-SAVING: its home without the optimizer takes the solve's parameters, so the held tank reaches it.
- R13-INPUT-RANKING: with the option on the tank sensor ranks with the sensors a feature cannot work without.

## 8. What a home sees

Updating changes nothing with the option off. With it on and a tank sensor that reads, the pump stops heating a tank the source already holds from the first cycle on, and the reported saving loses the part that was this hot water; without a tank sensor the pump keeps its duty and the source's sensor says that it waits for one.
Open: a source that holds the tank within 3 K (district heat) stays handed back after one failure until the season switch or a restart; the source's fuel for hot water is booked nowhere, before and after; free solar power does not go into a tank the source holds. A source that starts at the minimum itself (45 to 50 C) is handed back within days and stays so, as the pump then starts first: today's plan and cost, with the reason shown; until then its windows read 1.54 K h a day under the minimum today and 2.29 with the design, which the option's text on the source's start must prevent. A pump whose charge no entity shows still passes for the source.
Not measured: the repository's suites on the prototype; #5170's harness beyond one plant (8 of its 48 cells); a charge shorter than a cycle. Designed but not prototyped: the charge flag on the duty record, the fuse advisor's skip, who asked for a charge (the pure rule is, its reading in the coordinator is not), the advisor's wait without a reading, the log line, the silent set-point advice.

## 9. Live review, eight objections

1. One short reading hands a healthy boiler's tank back: **taken**, with one limit. The second reading in a row counts; a first one more than 3 K under the minimum still counts at once, because waiting there costs a dead boiler's home 5 K h once instead of 1. The lag is measured in section 4.
2. A season switch that drops out forgets the failure: **taken**. Only `off` and the option's own `disabled` forget; a row for each code.
3. "The source" while the pump itself charges: **taken**, code `pump_heats`, handed back until the source is seen at work; the row in section 6 covers the house without a hot-water set-point.
4. A charge while the sensor is unread passes for the source: **taken**, a new charge and a new turn are asked for.
5. The reason is a raw word: **taken**, translated states and README's table in commit 5.
6. The option's text is untrue of a pump that is not steered: **taken**, the text in commit 5 says both.
7. The fuse advisor reads a held tank as a house without hot water: **taken**, it is skipped; row in section 6, test in commit 3.
8. The driven tank remembers every charge, the prototype only one that runs now: **taken**, the flag is this group's, in commit 2; nothing is asked of the step pass for it.
