Fix done: ab2f7f9fb7d033abf16570716f346369f947886a

On refs/heads/handoff-wip/r13-nzone-bare-valves, with R13-NZONE-ROOM-LAW at 74b85c5292 merged in. Limits, proof, warnings and judgement are pure functions; the room plan behind the live plan asks them and diagnostics show the answer. Nothing writes to a valve.

- Limits as the owner set them: unproven valves shut at most half of the radiators; open-or-shut from +5 C, 25 % from +2 C and otherwise 75 %, both by the coldest hour of seven days; a short, stale or missing forecast is cold; below -5 C at most half of the rooms, the proven too.
- Each limit was moved or taken out, 36 changes, and a named check went red each time. Home Assistant gone for 12 hours: no room under 10 C from -25 to +8 C outdoors; with the limit by weather out, one is. For a week: none under 5 C, also when it turns to -10 C and the forecast was 3 K too warm.
- Null control at the head: 0 of 50 golden scenarios and 0 of 134 houses move.
- Whole scripts at the head, exit code 0: entities 3530, features 6456, features_plan 769, features_inputs 483, features_actuation 768, features_model 1253, features_surface, features_cycle, doc_claims 496, guard_pins, physics_metamorphic, golden, structure, finite_boundary, harness_headers, deployment_shape. No budget raised; architecture score +0.0014.
- Red, and the same without this change: typing_ruler (4 errors) and class_ratchet (2 classes). Carry: R13-NZONE-ROOM-LAW
- prepr, scoped (its log says the code steps were skipped), refused three things: no clean merge with main and no raise section, both the chain's, and one carry line, since taken out; not run again. The licence box is a person's to tick.

Decided here, for the review to judge:
- "Very cold" is -5 C, round 3's figure, without its way back; weather nobody knows counts as it.
- In the plan a valve follows the thermostat's band down to its share, not a step: the search needs a slope.
- The warning's figures are the review's own run at seven days, October to April: one room in three (shut) and one in six (25 %) under 5 C within two weeks.

Needed from R13-NZONE-ACTUATION: daily lows in the forecast (the cycle asks for hourly rows; where a service gives two days of them, an unproven open-or-shut valve never closes); a store for yeses, proofs, last orders, held rooms and good days; the timers of the test and its monthly repeat; a person's move; the pump's order first at a stop.
A thermostat counts nothing towards the least flow, so one such valve beside thermostats rarely closes. Carry: R13-NZONE-ACTUATION
Left to R13-NZONE-BARE-FORM: the words in form, card and docs/configuration.md, and which way a relay opens its valve.
Not run: whole days on the test bench, a real valve, arch_score.py after the merge (660 passed before it).
