INCOMPLETE
# R13-EMITTER-KNOWN, second reader, from the home's side
Head read: d66a586bc8 (after 4f86282669 one production line changed, the savings' reference basis from 7 to 8; the rest is tests).
Everything below is by reading. The one probe (eight homes over v12.0.0, main and the head) ran for v12.0.0 and was cut before its figures were seen; nothing here rests on it.

## Findings
None proven. No note was sent to the builder.

## Suspicions, not settled, the weightiest first
1. A slab fed around the valve: the claims file has the baseline of valve_upper_direct_slab rise from 127.8 to 172.5 (35 %), where most other houses behind a valve rise about 15 %. If the reference heats the tank to the radiators' hotter curve and the slab drinks that water raw, the reference overheats the lower floor and the saving shown is too large. Not run.
2. The form asks whose loop the return sensor is in only once the sensor is stored (config_flow, the `when` of CONF_FLOOR_RETURN_LOOP). Whether a person who adds the sensor is asked in the same visit is not followed.
3. A changed loop answer is no sensor change for the learners: SENSOR_LEARNERS holds entity ids only, so what was learned while the reading fed the other floor's slab stays. Weight unknown.
4. A home whose highest tank temperature is below the new, hotter curve: whether the plan then runs at full heat, and what the person is told, is not followed.
5. ValveCurveShift.observe: with no sign that the loop runs, water colder than the curve ends an upward shift at once. The comment names two causes; a tank cooler than the curve may be a third. valve_sample_owner, which could rule it out, is not opened.
6. _async_learn_emitters now publishes emitter_output every cycle, before only on a change, and the key of house_emitters now holds the zone groups too. What either costs on a slow computer is not measured.

## Followed and found closed, by reading
- Carry RCA-R13-1: the house scale goes back to its default when its count is 0 (_stored_learner), the hot-water standby rate to the setting (load in dhw_learning).
- One count rule (fabric_learning.taught) is read for COP, sun, buffer, house scale, lower floor's ratio, zone groups' ratios, emitters and hot water. A missing count is kept and a seed is exempt, as the design's verdict asked.
- start_uas and nzone_start_uas take the weaker figure by zone and by group; told sizes keep theirs; a zone that loses nothing falls back to the nameplate.
- The step count has one owner (_worst_substep_rate); nzone_substeps and n_substeps both read it, and it is never under the nameplate's.
- The written flow stops at 45 C with a floor behind the valve, else at 55 C, never over the pump's outlet limit, and only where the plan writes the valve.
- The verdict's point on that ceiling: a check now says that a pump small for its house is written 45 C too, where the old one said the ceiling never lowers the nameplate's figure. The claims file's paragraph does not name this change.
- The return reading goes to the slab of the floor named (read_fields); only that slab is published as measured (slab_reading_flags).
- The defrost window always exists, also without a defrost entity.
- The new word first_figure reaches the diagnostics download only.
- Strengths stored by v12.0.0 are not cut at the top: the bounds 0.1 to 5 hold on both sides. This rests on the tests' description of that record; v12.0.0's own code is not opened.

## Unread
The test for the count rule over every learner exists; whether it fails without the rule is not run. Not read: the card's changed lines, the docs and form texts, the test bodies, the loop answer in topology and setup_check, sysid, and what reference basis 8 does to months already booked.

Left: the walk of eight homes with restart, missing sensor, a person's change and the first day after v12.0.0; suspicions 1 to 6; the sibling places; the unread parts above.
