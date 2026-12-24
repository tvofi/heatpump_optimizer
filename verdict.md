Fix review: blocked 589064072a7e0db13f71e562dcefd6b81f6b549a regression: a displace whose step ends while its topic is being sent is forgotten, and if the next step plans the value recorded before it, the tick sends nothing and the device keeps the ended step's displace

pending-ci: gate

What is judged. Part 4 of the solve pipeline, 18316ac1 to 589064072a, against the design 4c03bf2c1a and its approval 4b6f2e960f. By its design this part is a repair (D16-s2-01 and the lost "off"), not a pure move, so the null control is that a cycle inside one step sends what it sent before. No handoff body exists on the branch the order names; its claims could not be read.

The finding that blocks.
- Where: coordinator.py async_publish_ecl110_command, with heat_curve.py publish_ecl110_topics and already_sent.
- What happens: the tick sends step 1's displace on the first topic and that call lasts past the quarter. The new question between the sends answers "ended", so publish answers False and nothing is recorded, although the topic has taken the value. The record still names step 0's displace. The tail cuts again for step 2. If step 2 plans the same displace as step 0, already_sent reads it as in force and nothing goes out. At a step boundary only changes are sent, so the ticks after it are silent too, until the plan's value changes or the next cycle sends without that question.
- Measured with this part's own test driver, displaces 2, 9, 2, 2 instead of 2, 9, 5, 5 (ev/back.py, ev/back.txt). Minutes of step 2 in which the set topic stands on 9 where 2 is planned, of 13 read:

| slow call | base 18316ac1 | this head | with the trial repair |
|---|---|---|---|
| none | 0 | 0 | 0 |
| the tick's set topic, both topics configured | 0 | 13 | 0 |
| the tick's JSON topic, both configured | 0 | 13 | 0 |
| the tick's set topic, the only one | not run | 13 | 0 |
| a later call | 0 | 0 | not run |

- Null control: with displaces 2, 9, 5, 5, where no value returns, no minute is wrong on either tree. All of this part's tests use such a series, so none of them can see it.
- Why it is likely: a plan that returns to the earlier displace after one step is ordinary, for instance after a price peak of one quarter.
- Repair tried here, not required in this form: when the step has ended during the publish, the coordinator drops its last payload, so the next step's value is always sent. Two lines; the last column above. A test with a returning value belongs with it, at the set topic, at the JSON topic, and with one topic alone.

Read and right.
- run_writers: a new cut before each writer, one more pass where a step began, True where the second pass outlasts its step. A solve that stamps a new step during a save changes the stamp, so the pass is counted as late and corrected.
- The supply is stamped with the instant its command was read. The lost "off" is then the tick's to send.
- The persistent curve arm puts its earlier record back when the step ended during the save. That record holds only flat values, so the copy is whole.
- Frequency and valve record only what was sent; neither has the fault above.
- The rewrite of _band_kw, flow_command and the valve target gives the same values for the same inputs.
- The control in features.py note 10b now expects the newer step from the cycle's own tail, which is what the part changes; the experiment is its remaining control.

Notes.
- claims.json and claims.md of round 4 were written before the last commit and now say "false" for C79, the rounded displace, which the code still does, and for C33, a module missing from the architecture map. Batch C has since added that module. Run claims.py again after the join, so both read true. Carry: dismissed: part of the same repair commit, checked at the next head
- The branch stands on batch C at 18316ac1; batch C is now at 2566b9b8 with batch B in it. A trial merge of the two is clean but for the structure budget, which the merge driver settles and which must be measured again. Carry: dismissed: checked at the next head
- The body is owed: D16-s2-01 with the null control, the "off" found in design with its release note line, the known limit with a slow device, and the score line. Carry: dismissed: body text, read at the next head
- An error in the new cut inside the tail now stops the writers after it; before, the cut stood ahead of the tail and stopped them all. Carry: dismissed: no worse than before

Not run by me: every whole test script, the 32 cells, the release and unload rows, the planted faults and the gate. The branch's log says 25 of 25 planted faults are found; I have not seen that list.
