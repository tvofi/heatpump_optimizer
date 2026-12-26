Design review: revise 87cb601305020d8e202479d11a69e23012282223 class-open: four supported set-ups, none of them in the matrix, draw a false question from right entries

The shape is right and stays: one pure judge, one history reader, nothing written, removal last and in the same release. Of the nine points on dc81cf69, seven are answered in full and two (4 and 8) for what they named. The three points below are new. Each is one fact that a rule takes from the wrong place, and the product already has the right place for it. No new module, rule or limit is needed, and the group stays L.

**How measured.** The note's own `spike/setup_check.py`, reader and plant on main fa4cebec with `SPIKE.patch`, ten houses a row, right entries, only the stated fact altered. First the control: `rows.py` gives 0 of 370 and `extra.py` gives `extra.txt` byte for byte; `slots.py` finds no slot left out. Synthetic figures, with the note's limits. No test suite was run, and the architecture score was not re-run.

| probe (right entries) | wrongly questioned | null |
|---|---|---|
| tank of 200 l without a probe, no valve, house slots as the product pre-fills them | 10 of 10 (`same_sensor` and `hot_water_answer`, house supply and return) | no tank 0 of 10; tank with a probe 0 of 10 |
| mixing valve, no tank, one sensor on the shared return | 10 of 10 (`same_sensor` and `hot_water_answer`, loop return) | no valve 0 of 10 |
| the mode slot holds a status sensor, summer, direct floor | 10 of 10 (`level`; 2 also `order`) | word read as the product reads it 0 of 10; duty sensor kept 0 of 10 |
| the same, summer, valve | 3 of 10 (`order`, both house pairs) | word read as the product reads it 0 of 10 |
| hot-water window on two days a week, nothing drawn between, minimum 50 °C, tank loss 2 W/K | 9 of 10 (`level`, hot water) | window every day, same minimum and loss 0 of 10 |
| the same, loss 1.5 W/K, minimum 50 °C / 45 °C | 6 of 10 / 2 of 10 | as above |

## Revise points

1. **`class-open`: which waters are apart.** design.md section 1, "Loop water apart from pump water"; `loop_apart` in the spike's `setup_history._evidence`. One yes or no stands for every pair, and it is true for any valve and for any tank volume other than 35 l. It is wrong in two set-ups:
   - *A tank without a probe and without a valve.* `flow_meter.house_probe_suggestions` pre-fills the house slots there with the pump's own supply and return sensors, because `flow_meter._separated` counts only a throttling valve or a probed tank. The check then questions the product's own suggestion. The user cannot clear it by a true entry: the tank is there.
   - *A valve without a tank.* The valve mixes loop return into the supply. So the supplies differ, but what goes back to the pump is the loop's return water. One sensor in both return slots is right there. The matrix rows with a valve all have a tank.

   Fix: decide it per pair, supply and return, in one function that the pre-fill and the check both read, so that the product never questions what it suggests. Where that function cannot know, the verdict is `unchecked` and the page asks, as the note already does for 35 l. Add both rows, and drive the pre-fill's own output through the check as a test.
   Carry: R12-OWNER-ASSISTANT-GUIDE

2. **`class-open`: the mode word is read more trustingly than the product reads it.** Section 1, "The pump heats" and "Not a hot-water run"; `setup_history._duties` calls `pump_mode.capability(state)` without `strict`. The mode slot accepts a plain `sensor`. For one, `pump_signals` reads through `pump_mode.validator_for`, which refuses "heating", "cooling" and "hot water", because a status sensor says "heating" in a hot-water run too (`_STATUS_AMBIGUOUS`). The check takes that word as "heating only, no hot water", so every hot-water run counts as room heating. Fix: read each recorded state through the same validator; such a word is then not known. Add the row, summer included.
   Carry: R12-OWNER-ASSISTANT-GUIDE

3. **`class-open`: the hot-water minimum holds only in the user's time windows.** Section 1, "Hot water was asked for", and the 15 °C limit. The field says "during the periods above", and outside them the tank may cool to `dhw_idle_min_temperature`, 20 °C by default. The rule compares every hour with the window's minimum, and section 3 even lists the windows as an entry no rule reads. The rule holds with daily windows: 0 of 10 with the default two windows and with a single morning or evening window. It fails when the windows name only some days, which the field's grammar offers ("weekend 08:00-09:30"), and the check runs days later. Fix: judge only the hours in which the schedule asks for hot water, by `dhw_schedule`'s own resolution (day fields, then holiday, then ordinary windows), and put what it reads into the finding's id. This replaces nothing and adds no limit; "away" and "switched off" become two more hours not asked for. Add rows with a daily window and a weekend window.
   Carry: R12-OWNER-ASSISTANT-GUIDE

**The matrix follows from these.** It names neither the plant layouts (`topology_layout`) nor the hot-water schedule. A search of the note and spike for "layout", "shunt" and "direct slab" finds nothing. Beside the rows above, name `valve_upper_direct_slab`, where the lower floor takes tank water past the valve: point 1's function must answer for it.

## The nine points on dc81cf69

| point | state |
|---|---|
| 1 hot water without a tank sensor | answered; both summer rows re-run, 0 of 10 |
| 2 cooling without a mode | answered; four rows re-run, 0 of 10. The test needs no limit and does not depend on the pair's order |
| 3 one heater signal of two | answered; either one missing gives `unchecked` |
| 4 which emitter the loop has | answered for the emitter; the loop's place in the piping is point 1 above |
| 5 a question that cannot be cleared | answered by one general rule, the entries in the id; the cases re-run as stated |
| 6 part power | dropped, as recommended |
| 7 every temperature slot | answered; two tables checked against the forms |
| 8 missing wrong entries | answered: columns I to M, and rule 6 beside them. Dropping rule 6 is justified by its figures. The missing right set-ups are the points above |
| 9 limits and window | answered; `power` reads the newest 20 hours |

## tvofi's rules

- **Mechanical first: holds.** Part 1 has no model. Part 2 leaves the model only free text and its contradictions, which no form can read, and its answer is a question or a field name, never a value.
- **Sensor in the wrong role: holds in substance.** The note has no section of that name; its section 1 rules and section 7 cover it. The simple check does the job, with no model. tvofi's own example (pump return in the loop slot) is found in 10 of 10 floor houses with a tank or valve and a known duty, 8 to 9 of 10 with radiators, and none in direct piping, where the note says why.
- **Privacy: holds.** Part 1 stays in the house. "A text is sent only if it is the text last shown" closes the first set-up's gap, and a sensor name leaves only inside such a text. The key names of the answer format go beside it, and the page says so.
- **Simple and general: holds.** Every rule and limit is listed with a reason and what happens without it. No limit was added for one failed row.
- **No set-up worse: holds for plans.** No solver, plan input, learner or plant file changes, so byte-identical plans are the right null control and there is no cost per row to compare. A false question is the only harm this feature can do, which is why the points above block.

## Decisions, not revise points

- **decision: owner.** Whether a model still pre-fills the 11 answers of the first set-up. Still open; the note now states both outcomes. Recommended as before: remove it in 1c.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **decision: orchestrator.** The zone proposals of R12-NZONE-CONFIG-FLOW in the tuning path. Still open; I agree that group drops this half.
  Carry: R12-OWNER-ASSISTANT-GUIDE

## Notes for the fixer

- **The new heater setting.** The note words it as a question with three answers. The spike has a yes/no switch labelled "Electric heaters are included in the power meter". Prove that saving that page untouched stores nothing: a stored "no" turns the power check on for a meter that sees a heater. Ask it in the note's words.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **The floor-return field's help text** says a reading more than 12 K above the room "raises a repair notice". That notice goes, so the text changes in six languages.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **Which slab the return belongs to.** `design/r12-owner-emitter-conductance` gives the reading to the lower slab, else to the upper. This note reads only the lower floor's answer, so floor heating above radiators is silent. Safe today; use that design's answer once it has landed.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **Architecture score.** The note still reads dS -0.0006, not admissible, by one statement. Part 1a pays it before its handoff, as the note says.
  Carry: R12-OWNER-ASSISTANT-GUIDE

## Checked and in order

- **Owner and siblings:** among the 25 newest design refs, no other one claims a set-up check, the gap advisor or the new setting.
- **Evidence plan:** failing tests first, mutations per limit, null control, previews of page and card in light and dark, desktop and mobile. The rendered previews do not exist yet; the note plans them for the fixer.
- **Size:** three pull requests, L.

Seat tokens: not reported by the harness for this seat.
