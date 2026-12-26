Design review: approve 697059b1e85de4443816475bd2e49aaa11990607

Third note. Every point of the verdict on 87cb6013 is answered, both uses of the language model are gone, and the checks for the 11 answers are designed, spiked and run, not only listed. Four findings go to the fixer as preconditions. The first is a small loss the new page order brings; it is a repair inside functions the note already changes, so a fourth note would add nothing. The fix review holds the pull request to them.

**How measured.** The note's spike on main fa4cebecc8 with SPIKE.patch. rows, extra, first_setup, slots and reader give the published text byte for byte; prefill gives the published hash; the crossed axes give 0 questioned of 8,064 houses, and 160 of 4,032 with the "one circuit" reading put back, as the note says. The three older mutations, "tempered" and the architecture score were not run again. Two probes of this seat's own are described at findings 1 and 2. Synthetic figures, with the note's limits.

## The verdict on 87cb6013, point by point

| point | state |
|---|---|
| 1 which waters are apart | answered: process_plant.waters_apart, per pipe, read by the pre-fill and the check. flow_meter._separated has no reader left in the spike. The table is right for each selectable layout, the slab beside the valve included |
| 2 the mode word | answered: validator_for with the live entity's options. The slot takes select, sensor and input_select only, so no other kind of entity slips past it |
| 3 the hot-water minimum | answered: only hours the schedule asks, by dhw_schedule's own resolution; what is not recorded about the past gives silence |
| the matrix | answered: crossed axes in place of rows, and they found two readings nobody had named |
| the first set-up's pre-filling | settled by tvofi ("Yes, remove it."); one outcome in the note, in 1c, never without 1a |
| the zone proposals | settled by the coordinator; the other group drops them |
| the heater setting, the help text, the score | answered in the note; dS 0.0000 is the note's figure |

## The checks for the 11 answers

They are the 11 the quick path asks: five yes/no questions, structure, era, foundation, area and two emitters. Each has a line with what can be known, the check, when it runs and what the user sees.

- **Built and shown:** the five yes/no answers, by one table (_ANSWERED_BY) from chosen sensor to question. All eight combinations of the three sensors were run, nothing is written before the submit, and the page returns once at most.
- **Built, weaker, and said so:** the lower emitter (3 of 10 radiator loops, only one way) and the four building answers together.
- **Cannot be known:** the upper emitter, and wood without a probe; the help text carries them. That is honest: no slot holds a reading that could answer.

## tvofi's rules

- **Mechanical first: holds.** No path to a model is left.
- **Privacy: holds.** After 1c nothing leaves the house, so no sensor name does.
- **Sensor in the wrong role: holds.** The note has no section of that name; the rules of section 1 and "What is not found" cover it. Pump return in the loop slot is found where the entries prove two waters, and the page asks one question where they do not.
- **Simple and general: holds.** Seven rules over tables of roles; every limit has a reason and what happens without it. No limit exists for one failed row.
- **No set-up worse: holds for plans.** No solver, plan input, learner or plant file changes, so there is no cost per row to compare. Finding 1 is the one place where a set-up loses something, and it must be repaired.
- **Combination matrix:** in the note, with the reason for each kind left as today. Finding 2 adds the one axis it lacks.

## Findings for the fixer, each a precondition

1. product-tradeoff-regression: the new order loses a suggestion for two-zone houses. Today the questions come first, so the device page knows of two zones and proposes the valve's write target (mixing_valve_write_target_kind) for a pump whose register says water-temperature control; modbus_prefill._plant reads two_zone from what is stored. With the device page first it is not stored yet. Run through config_flow._suggestions with such a snapshot: two zones, questions first: four proposals; device page first: three, that one missing. One zone: equal. The note does not mention it.
   Wanted: 1a proposes it once the two-zone answer is known, or keeps it by another simple way, with a test that a two-zone house with that register gets the same proposals as on main, over the whole quick path. Read the other direction too: the comment at the end of async_step_device_prefill (D17-s2-02) says that windows kept there switch hot water back on after the questions; with the new order the questions write last.
   Carry: R12-OWNER-ASSISTANT-GUIDE
2. class-open: "building reads no axis" is true of the rule and not of the figure it reads. The learned correction also takes in heat the pump did not make: people and appliances above the model's fixed 0.3 kW, and a stove without a signal. No gate of the learner refuses those hours. The note's test of right answers is a division of two table values with none of this. Probe: the product's own learner step, 90 winter days, sensor noise 0.05 °C, five draws.
   - Answers that are right by the form's own help text: 15 houses, 50 to 160 m², three eras, 0.3 to 0.7 kW from people, with and without a 2 kW stove in the evening: 0 of 525 questioned, lowest factor 0.45. So the rule is safe where the answers are right, and this does not block.
   - The house the note itself calls right, answered 1960 or older by its year and renovated to the 2005 standard: factor 0.35 with 0.3 kW, not questioned; 1 of 5 with 0.6 kW, 3 of 5 with 0.7 kW. With a stove it stands at the edge. So the sentence "no right answer in the table is questioned" is not true as written.
   - At the edge the finding comes and goes: the rule asks only while the factor stands exactly on the bound, and noise lifts it off again, so a weekly check may raise and clear it in turn.
   Wanted: rows with other heat for this rule in the evidence plan; a question that names a renovation and heat from a stove or people beside the four answers; and one steady reading, so that noise at the bound does not raise and clear it. No new limit.
   Carry: R12-OWNER-ASSISTANT-GUIDE
3. sibling design: design/r12-owner-combi-layered says that one entity in the buffer and hot-water slots is one probe when combi_store is set, and it removes the combi code. This note reads one_tank from params.combi_tank_active. When that field goes, same_sensor would question every combi house with one probe, a right entry. Section 6 does not name that group.
   Wanted: whichever of the two lands second reads the stored kind (combi_store), with a test: a combi house, one probe in both slots, nothing questioned, before and after the migration.
   Carry: R12-OWNER-COMBI-LAYERED-P0
4. A thermostat change silences the tank check for a while. The hours count only since the entry last changed (modified_at), and climate.set_temperature writes the target into the entry's options (coordinator.async_set_target_temperature), so each change starts the count anew. That errs to silence, so it is safe, but a house whose thermostat is turned daily may never have its tank judged. Name the reason on the page ("too few hours since the last change"), and record how often it happens on the recorded installs.
   Carry: R12-OWNER-ASSISTANT-GUIDE

## Notes

5. Part 2 is closed by the note: explaining findings and suggested figures go with the model, beside the two uses tvofi named. The brief of this review counts both uses as removed, so it is no open decision here; tvofi should read it in the group's next line, since the roster's text still asks for part 2.
   Carry: R12-OWNER-ASSISTANT-GUIDE
6. handoff/r12-owner-assistant-guide-p0 repairs files that 1c deletes. The note is right that it should not merge; the coordinator stops that group.
   Carry: R12-OWNER-ASSISTANT-GUIDE
7. Rendered previews of the new options page, the first set-up in its new order and the card without its section do not exist yet. The note plans them in light and dark, desktop and mobile; 1a and 1c owe them before their reviews, and the texts in six languages with them.
   Carry: R12-OWNER-ASSISTANT-GUIDE

## Checked and in order

- **Owner:** one pure judge, one reader of history, nothing written. Places that judge a sensor's set-up fall from four to one.
- **Order and size:** 1a, 1b, 1c in one release, removal last; L holds.
- **Open decisions:** none.

Seat tokens: not reported by the harness for this seat.
