# Design: R13-HYBRID-SOURCE, one answer to "does the other source make the hot water now" (second round)

Base `ec1084575a6c` (head of `handoff-wip/r13-hot-water-step-wip`); the prototype also applies to main `463533c559`. Predecessor R13-SEAM-STEP-PASS has no branch: section 6 says what to re-read. Finding: #5164 (D17-s1-01). #5170 has left this group and is built alone. `spike/` never merges: prototype, probes, `spike/EVIDENCE.md` with every table, `spike/NOTE-1.md`, the first round's note with its refused alternatives in full.

Fault: the option "It makes the hot water" reaches the learners' freeze and the drawing alone. Planner, pump control and comparison go on as if the pump made it: 4 to 6 kWh a day planned for a tank the source holds.

## 1. Owner

`hybrid_source.py` owns the answer, in its `Observed` record, written once before each solve. Readers: the solve's parameters, the pump arbiter, the set-point advice, the payload. `duty_switch.py` owns one new fact, whose order a charge belongs to. Unchanged owners: `store_short_of_tap` in `thermal_model.py` (too cold for the tap), `freeze_fields` (the learners' wider question), `legionella.py` (the disinfection cycle, always the pump's).

## 2. Shape

1. **The answer** (`cycle_fields`; its one side effect is to clear the charges it reads). Yes when the option is on and the source offered, it is available, the house has a hot-water tank of its own whose sensor reads, the tank is at or above the hot-water minimum, and it is not handed back. Else No with one code: `not_asked`, `no_hot_water`, the availability codes, `shared_tank`, `tank_unread`, `tank_short`, `pump_heats`, `handed_back`.
2. **Hand-back.** The tank is the pump's from the next solve, with today's whole plan, when it reads more than 3 K below the minimum, or below it twice in a row, or when the pump begins an **unasked** charge (`pump_heats`).
3. **Unasked: whose order a charge belongs to.** Only a charge that begins after a control pass has written the gate (the set-point that starts nothing, 30 C), with no charge running and nothing asking for hot water, while the tank is the source's. A charge already under way belongs to the order before it: yesterday's plan as the setting becomes Yes, a boost, a pinned hour, a disinfection cycle, whose charge may outlast its last step. So the record carries `gate_stood`, set as a pass ends (`end_pass`), and `note_charge`, which runs on every pass, raises `unasked` and `charged` until the solve reads and clears them. Where no control pass runs (pump not steered) the solve's own last reading takes the pass's place.
4. **The source goes first, one try a day once handed back.** The idle step keeps the tank's set-point at its gate while the answer is Yes, and also while it is `handed_back`, until the tank reads within 3 K of the minimum: then the full set-point stands for 24 h (`rest_until` on the record) and the next try follows. Planned charges go on as today. Without this the full set-point starts the pump at 50 C, before a source that starts at 48, which then can never show that it heats. Under the minimum, unread or unavailable: the full set-point, as today. One property, `Observed.source_first`, is the arbiter's only input (`ArbiterInputs.source_first`); `_idle_row` and `_sweep_tank_cold` read it.
5. **Trusted again** when the tank, charged by the pump since, has cooled, turned above the minimum and risen 3 K with no charge of the pump since the reading before. Only the season switch's `off` or the option's forgets a hand-back. In memory: a restart trusts until the tank falls short once.
6. **One application.** `_solve_hubs` in `coordinator.py` adds `HELD_TANK` on Yes: no use, no learned target, no standing loss. Plan, tank curve, what-if and comparison follow; a due disinfection cycle is still planned.
7. **Shown** with the option on: `makes_hot_water` and `hot_water_reason` on the source's sensor, one log line a change, no set-point advice on Yes.

```mermaid
sequenceDiagram
  pump_arbiter->>duty_switch: note_charge, then end_pass(gate written)
  coordinator->>duty_switch: take_charges (charged, unasked)
  coordinator->>hybrid_source: cycle_fields (season switch, price, tank, charges)
  hybrid_source->>coordinator: Yes, or No with a reason
  coordinator->>coordinator: _solve_hubs adds the tank's fields
  pump_arbiter->>coordinator: arbiter_inputs with source_first
```

Rules added this round, each general: a charge belongs to the order it began under; the source starts first, and a try that fails costs at most one cooler tank a day. Those of the first round, with their ablations, stand in `spike/NOTE-1.md`, sections 2 and 4. With the option off, or any No but `handed_back`, solve, rows and payload are today's bits, the two new keys aside.

## 3. Decided

- **Free solar power does not go into a held tank.** The plan has no price for the heat it would replace, as the source's fuel for hot water is booked nowhere, so it cannot tell a gain from a loss. The minimum rests on the tank's reading and not on this, so no choice here leaves the tank cold; a person can still boost. The option's text says so.
- **Home Assistant's stop** leaves the set-point at the gate, now for months where it was for hours. R13-SAFE-STOP lends the set-point back before each off where its relay time is set; an orderly stop without one leaves it. Carry: R13-SAFE-STOP
- **Time not booked in a hybrid house cut in mid-solve** (2.542 for 2.550 kWh): the floor of 3 minutes in `pairs_interval`, `accuracy.py`, at most 3 minutes of draw a cut. It is the books' and not the hot water's, and R13-SEAM-LIFECYCLE, which books at an end, is not in this base, so it was not measured again. Carry: R13-HUB-SPLIT
- **Reason codes** get translated states beside `refusal` and `freeze_reason`, in `strings.json` and six languages, and a row in README's table of the hybrid entities: commit 4.
- **Refused** (reasons in `spike/NOTE-1.md`, section 5): `dhw_enabled` off; `dhw_blocked`; the two-hour suppression; believing the season switch; no memory; any rise; only a lower minimum; a stored hand-back. New: **no proof at all**, handed back until a restart or the season switch: one day without the boiler then costs the season. **The gate at every idle step while handed back**: a dead source then costs 0.97 K h a day, three times one try a day. **The gate outside the use windows only**: the source did not come back in 30 days.

## 4. Measured

Every table and the commands are in `spike/EVIDENCE.md`. #5164's harness, run in the first round: tank at 50 C 4.64 kWh a day before, 0 after; at 41 C, under the minimum, 5.58 and 5.58.

**A driven tank, 30 days, real planner, the pump's own thermostat** (`spike/tank30.py`; no supply switch, pump 50 to 55 C, source 48 to 56 C, minimum 45 C). Share of time trusted, the pump's kWh a day, K h a day under the minimum in the use windows:

| | today | first round | this design |
|---|---|---|---|
| no charge under way at the change to Yes | 0 %, 4.00, 0 | 100 %, 0, 0 | 100 %, 0, 0 |
| a charge under way at the change | 0 %, 4.00, 0 | **0.1 %, 4.00**, 0 | **100 %, 0.02**, 0 |
| the source out for one day | 0 %, 4.03, 0 | **34 %, 2.70**, 0.09 | **92 %, 0.32**, 0.09 |
| the source dead from day 2 | 0 %, 4.84, 0 | 8 %, 4.58, 0.03 | 8 %, 4.65, 0.31 |

The last row is the price of the tries: with the source dead for good, about a third of a K h a day, a quarter of what the same house with a supply switch has today (1.31). Sources from 46, 51 and 45 to 50 C: the first two rows alike. A burner that is late: 45 to 50 C by 5 minutes, 96 % and now 100 %; 46 C by 10 minutes, 20 and now 54 % (4.40, 3.57, 2.02 kWh). A second price and draw pattern: out for a day 34 and 95 %, dead 0.36 K h.

**The real coordinator with its control passes** (`spike/track_charge.py`), four houses (duty sensor; start hysteresis only; neither; no supply switch) by four tracks. Houses with a false hand-back, first round and now: a charge under way at the change 2 and 0; after a boost 4 and 0; after a disinfection cycle 2 and 0. A charge the pump really starts by itself is caught in both houses with a duty sensor, before and now, and the source is trusted again at the first 4 K rise. Null, neither entity: trusted throughout.

**24 kinds of house** (`spike/kinds.py`, digest of the payload). 13 the same to the digest at both ends, 10 answer Yes and plan 0 kWh, and one, the tank at 44 C, is the source's for one reading more (a dip), then the pump's: 4.91 and 4.94 kWh. The three the first round left out, all among the 13: tank sensor unavailable, combi tank in tank, operating mode Off with the option off.

Structure and score: dS 0.0000, no row rises; `tests/structure.py` is within every budget, as at the base. `tests/features_actuation.py` (764 checks) and `tests/features_dhw.py` (240) pass unchanged on the prototype.

## 5. Setups

| kind of house | behaviour |
|---|---|
| option off, no second source, no hot water, two tanks or no valve (not offered), no tank sensor or an unread one, season switch off or unread, tank under its minimum, the three combi tanks | the pump's, same bits |
| own tank, sensor reads, source available: one or two zones, with or without room sensor, cost, season switch or mode select; Comfort, Economy | the source's |
| no supply switch | the gate of 2.4; with one the pump is off on idle steps, and nothing changes |
| Off | the pump gets its tank back at the set-point, as today; only the published plan moves |
| pump not steered, or no set-point and no mode to write | no gate can be written, so a pump whose thermostat starts above the source's heats first and the source cannot show itself: handed back, today's plan and cost. The option's text names it |
| a source that starts less than 3 K above the minimum and late (46 C, 10 minutes) | handed back at times, as its try ends before it starts: trusted about half the time. The option's text asks for 3 K |
| a source that holds the tank within 3 K (district heat) | after one shortfall handed back until the season switch or a restart: today's plan, with the reason shown. The option's text asks for more than 3 K |
| a pump whose charge no entity shows | passes for the source |
| fuse advisor on a held tank | skipped: a horizon without hot water says nothing about a smaller main fuse |

## 6. Commits, tests, order

Each commit green alone, each new test red on the base:
1. `tests/features_model.py`: a cooling rate of exactly 0 loses nothing; null, 0.05 and above the same bits. Then the constant shared with `away.py`.
2. `tests/features_model.py`: the answer's table, a row a code; the hand-back on the tracks of `spike/answers.py`; **the charge's table of `spike/test_charge.py`**: under way as the setting becomes Yes, outlasting a boost, a planned step: not unasked; begun under a gate that stood, also between two solves: unasked. Its first four rows are red on the first round's wording. Two rows more for a pump that is not steered.
3. `tests/features_dhw.py`: tank at 50 C, no hot water in plan or comparison; at 44 C today's plan; a due cycle in both; the fuse advisor's skip. `tests/features_actuation.py`: the idle row without a supply switch for Yes and `handed_back` (the gate), `handed_back` after a failed try and `tank_short` (the full set-point); the sweep.
4. Payload keys, translated states, README, `docs/configuration.md`, `tests/golden/config_flow.json` and the option's text in six translations: "On when the source, not the heat pump, keeps the hot-water tank warm. The heat pump then heats the tank only while its sensor reads below the hot-water minimum, for the disinfection cycle, or when you ask for it; free solar power does not go into the tank. It needs that sensor. Let the source start at least 3 K above that minimum and heat by more than 3 K. A heat pump this integration does not steer heats by its own thermostat: set that below the source's, or the plan keeps counting its hot water."

What goes: `_reading_reason`, the second and third reading of season switch and price, the no-use literal in `away.py`. No golden has the option on, so both claim files stay. Mutation targets: each clause of the answer, of `note_charge`'s new line, of `end_pass`, `source_first` and `_rest`, both arbiter reads.

Order: after R13-HOT-WATER-STEP and R13-SEAM-STEP-PASS, last in `sensor.py`, before R13-NZONE-ACTUATION in `coordinator.py` and `pump_arbiter.py`. `dhw_planner.py`, `optimizer.py`, `topology.py`, `wood_fuel.py` untouched. From R13-SEAM-STEP-PASS: the answer stays a live input of the pass, and `end_pass` sits after the row is written. From R13-STEP-INPUT: `cycle_fields` runs before the solve, also in a cycle that does not solve. R13-INPUT-RANKING: with the option on the tank sensor ranks as needed.

Not prototyped: the fuse advisor's skip, the log line, the silent advice, the texts. Not measured: a pump that is not steered in the real coordinator (its rows are in the pure test alone); suites other than the two named in section 4.
