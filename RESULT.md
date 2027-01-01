Design done: 7a3e5ec2e0475d773bbfa45d20ba68af8b429dbb

Group R13-SEAM-LEARN-EVIDENCE, second round. Note: design.md on design/r13-learn-evidence; prototype, scripts and figures in spike/ there. Base d162a52a; origin/main 4989674191b5 has the same production code. Figures are base / prototype.

Points of the review
1. Silent mode reading beside a heat counter: settled. Silent now counts as "ask the plan", as on the base; only an excursion the entity's own change time proves refuses. House folds 99 / 99 with the mode failing every 10th, 3rd and 2nd read, metered basis earned in all. The counter exemption is gone.
2. "No samples gives way": settled. This group owns the rule, one function, and lands first. It is asked per value, so no row shares a count; capacity_envelope is never asked. Values with count 0 that load: 3 of 6 / 0.
3. Defrost lost when the window closes: settled. The window keeps its last instant. Store, ceiling and metered asks after a defrost at minutes 10-20: admitted / refused.
4. accuracy has no row: settled. A new room sensor voids the room band and restarts the evidence date; a new power meter voids the draw record. The history stays, with the reason.
5. Tank warmed by something else: settled. No charge where a power reading shows the pump drew nothing. House folds 239 / 239, scale 1.0007 on both.
6. Twin harnesses: settled. h71 9 / 0 failing checks, h72 1 / 0 admitted, m5 solar swap 0 / 1, named as failing tests. The D7 twin writes its own questions and cannot move; spike/twin7.py asks through the delivered cycle: 6 / 0, 1 / 0, 3 / 0, nulls equal.
Notes: the two learners with their own defrost rule are named exceptions; the log text is corrected. needs, anchor and count are dropped from the rows.

What R13-EMITTER-KNOWN may rely on is a paragraph of the note. One thing there contradicts its note a0d1ee4bdd: a value without any count is kept, not dropped, because the merged check for #5070 pins that. Its part 4 and test 4 change. The roster still lacks the edge: emitter after this group.

Found on the way
- With the count rule, a heat-loss refit or experiment the owner accepted would be lost at the next restart, as it is stored with count 0. The design stores at least 1.
- Cost: a mode entity that flaps while the pump idles, beside a heat counter: 90 / 61 folds, scale 0.999 / 0.977.

Not proved: the marks for fault, offline, cooling and stove (patched in a script), the bound on zone ratios, the humidity limit. Plan matrix and golden suites not run.
Suites on the prototype: 9 checks red, each listed in the note with its reason. One of them, the pull-request template check in tests/entities.py, was not run on the base. entities, plan, actuation, config flow, edge, validate and manual plan ran one step before the last. Architecture score dS -0.0042; the fixer pays it. The note is longer than the contract's two pages.

Questions only the owner can answer
1. May a settled heat loss follow a real change more slowly (3 to 5 days, not 2, after a 30 % change), so that an evening's open window moves it 3 % and not 17 %? Recommended: yes.
2. When a power, heat or flow meter, or a return, solar or valve sensor is replaced, may what was learned with the old one start again? Recommended: yes.
3. And when such a sensor is added for the first time? Pump efficiency or radiator strength then starts again too; today it does so only for supply, tank and lower-floor sensors. Recommended: yes, it was learned on a calculated figure.
4. A moved or recalibrated sensor keeps its name and cannot be noticed. Is a line in the guide that points to the reset buttons enough? Recommended: yes.
