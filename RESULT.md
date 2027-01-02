INCOMPLETE

Live review of R13-ONE-ENGINE-END, its own commits only. Production code read whole up to 3f95b09278, whose base is the step kernel at 4f22da566f; that last merge changed none of the group's own 483 production lines. There was no `Fix done` when the review ended, so there is no verdict. Findings in FOUND.tsv, the probes that show them in probes/.

Findings: five, all sent before a freeze. F1 and F5 (blocking), F2 and F3 (notes, older than the change) are corrected, each settled by my own run. F4 (note, one sentence of the body) is open. No blocking finding is open.

The runs below are of 6027a2632f to 0305090fe3 against the base of that time, unless another head is named. What the production code changed after them: why an off learner says nothing, one guard on one line, and the repairs of F2 and F3.

Which kind of house gets another plan
- 744 kinds of house (one zone, two floors, zone groups stated by hand or saved by the form, over one zone and over two floors, one group without heat, six kinds of tank and valve, with and without hot water, with and without learned figures), base against head, equal to the last bit: one step, a batch of steps, the steady house, the set-up, the capped step, the valve's figures, the zone splits, the quarter rule at 24 tank temperatures (p3_houses.py, p5_more.py). 124 whole day plans equal.
- Another plan, as meant: a group with its own minimum and a night target under it. Own minimum 19, own night 18.5: 19.0 at every allowance before, now 19.0 / 18.5 / 18.5 / 18.5 at an allowance of 0 / 0.5 / 1.5 / 3 K. Groups without a minimum of their own, groups the form saved, and day targets do not move (p5_more.py night).
- Another plan at every cycle, not only when a sensor fails (F4): more than one zone group over one zone, no valve, and no reading of the buffer tank. The tank starts at the 20 degrees of its room, as with two floors, where it started at the constructor's 40. Two groups the form saved, 35 l, seven half-hour cycles: at the fourth cycle space heat 1.0 kW where hot water ran; cost of the day 24.87 before, 24.84 now. Three groups, first plan: 25.43 before, 25.48 now, 25.35 from a tank read at 33 degrees (p9_cycles.py, p8_first_plan.py). No house is worse by more than 0.2 %.
- Another limit since the repair of F2: a written valve flow for groups of radiators may reach 55 degrees, not 45. 1224 houses, 3f95b09278 against 4f22da566f: 216 move, all with groups, none with floor heating behind the valve; no house with floor heating behind the valve gets more than 45 (p14_cap_held.py).
- No plan moves, only what is learned or shown: groups over two floors book the engine's loss in the emitter learner (upper + lower); a zone set to lose nothing leaves the house the total it measured; battery view and the day's refusal of groups on the groups' own masses and losses (52 wrong figures at the base, 0 at the head); a group without a thermometer of its own is off on the card and says why.
- Whole cycles of the coordinator: two runs of one tree can give another plan from the second cycle on, because the integration reads the computer's clock, at base and head alike. One zone with three groups, 300 l behind a valve: 1.63 kW where each reading of the clock takes 1 ms, 1.90 kW where it takes 20 s, the same at both. So only runs with that step held are a comparison (p9_cycles.py --tick).
- With that step held at 1 ms: two floors without groups, 300 l behind a valve, hot water, the first five cycles, 3f95b09278 against 4f22da566f: 44061 figures, none differs. Two floors with three groups, seven cycles, 0305090fe3 against 696222f63b: 55465 figures, equal plans; only the battery view, the learners' rows and the sensors that show them differ.

Does anything still read the removed way
- Stores: learned emitter strengths, level and splits of v12.0.0 and of the base load with the same meaning (p1_learner_store.py, p2_reanchor.py); every pair of 17 configurations, each with two learned levels, gives the same house loss after the change at base and head (p5_more.py edits).
- Update from v12.0.0 through the real start, two houses (one zone with two stated groups behind a valve; two floors with two groups of the form, no valve), seven cycles: the stores open and base and head give the same plans. Its limit: the learned house loss and ratios in those stores did not come back in this probe at either tree, so it does not show that they are kept.
- Replay and learners: a replay with every thermostat shut takes only the tank's standing loss where emitters are learned (0.19 K in an hour), as at the base (carry #47).
- Caches: 5496 single changes of a house's figures with the old house cached, none gives stale circuits (p6_cache.py).
- Services, card, diagnostics, tools, tests, dev: none of the 14 removed names is read (p11_names.py). Two readers of a name valve_store no longer imports were left in tests and dev (F5) and are repaired. Two places that asked the house under the groups (F2, F3) now ask the zones.

Tests
- The new checks of features_model.py, those of the repairs of F2 and F3 among them, and the night check of features_plan.py are red on the code of 4f22da566f and green at 3f95b09278 with the pins beside them: 268 ran, none failed (p7_drive.py). The new refusal row of features_inputs.py, whole file: red on the base's code, green at 0305090fe3.
- 56 one-line mutants of the group's own lines: 42 killed by its own checks and the pins beside them, 14 left; six of 1266 pins are red with all 14 in one tree, not told apart one by one.

Solve time: -3.0 % to +1.7 % processor time over six houses, calls -1.2 % to +1.0 % (p4_time.py).

Left: the frozen head (its delta, scoped gate, structure, mutation table, closures, archscore line); the body's open places and F4's sentence; the fixer's two harnesses at both ends; the card's checks; tests/setup_outcomes.py whole; whether the learned house loss and ratios of v12.0.0 come back after the update; a commit to coordinator.py, if one comes.
