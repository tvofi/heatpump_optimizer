INCOMPLETE

Live review of R13-ONE-ENGINE-END, its own commits only (base: the step kernel, now 696222f63b). Production code read whole up to ac6b3abe69. The runs below are of 6027a2632f to 0305090fe3, whose production code is one and the same; ac6b3abe69 changes two places after them (why an off learner says nothing, one guard on one line). Findings in FOUND.tsv, the probes that show them in probes/.

Findings: F1 (blocking) corrected at 6027a2632f before any freeze, settled by my own run. F2, F3 (notes, older than the change) and F4 (note, text of the body) sent.

Which kind of house gets another plan
- 744 kinds of house (one zone, two floors, zone groups stated by hand or saved by the form, over one zone and over two floors, one group without heat, six kinds of tank and valve, with and without hot water, with and without learned figures), base against head, equal to the last bit: one step, a batch of steps, the steady house, the set-up, the capped step, the valve's figures, the zone splits, the quarter rule at 24 tank temperatures (p3_houses.py, p5_more.py). 124 whole day plans equal.
- Another plan, as meant: a group with its own minimum and a night target under it. Own minimum 19, own night 18.5: 19.0 at every allowance before, now 19.0 / 18.5 / 18.5 / 18.5 at an allowance of 0 / 0.5 / 1.5 / 3 K. Groups without a minimum of their own, groups the form saved, and day targets do not move (p5_more.py night).
- Another plan at every cycle, not only when a sensor fails (F4): more than one zone group over one zone, no valve, and no reading of the buffer tank. The tank starts at the 20 degrees of its room, as with two floors, where it started at the constructor's 40, and each later plan goes on from the plan before it. Two groups the form saved, 35 l, seven half-hour cycles of the coordinator: published tank 40.0 before, none or 20.0 now; at the fourth cycle space heat 1.0 kW where hot water ran; cost of the day 24.87 before, 24.84 now. Three groups, first plan: 25.43 before, 25.48 now, 25.35 from a tank read at 33 degrees (p9_cycles.py, p8_first_plan.py). No house is worse by more than 0.2 %.
- No plan moves, only what is learned or shown: groups over two floors book the engine's loss in the emitter learner (upper + lower); a zone set to lose nothing leaves the house the total it measured; battery view and the day's refusal of groups on the groups' own masses and losses (52 wrong figures at the base, 0 at the head); a group without a thermometer of its own is off on the card and says why.

Does anything still read the removed way
- Stores: learned emitter strengths, level and splits of v12.0.0 and of the base load with the same meaning (p1_learner_store.py, p2_reanchor.py); every pair of 17 configurations, each with two learned levels, gives the same house loss after the change at base and head (p5_more.py edits).
- Replay and learners: a replay with every thermostat shut takes only the tank's standing loss where emitters are learned (0.19 K in an hour), as at the base (carry #47).
- Caches: 5496 single changes of a house's figures with the old house cached, none gives stale circuits (p6_cache.py).
- Services, card, diagnostics, tools, tests, dev: none of the 14 removed names is read (p11_names.py). Two places still ask the house under the groups, as v12.0.0 did: the written valve's cap (F2) and the slab in the day's refusal (F3).

Tests
- The seven new checks of features_model.py, the night check of features_plan.py and the new refusal row of features_inputs.py are red on the base's code and green at the head (p7_drive.py, features_inputs.py whole).
- 56 one-line mutants of the group's own lines: 42 killed by its own checks and the pins beside them, 14 left; six of 1266 pins are red with all 14 in one tree, not told apart one by one.

Solve time: -3.0 % to +1.7 % processor time over six houses, calls -1.2 % to +1.0 % (p4_time.py).

Left: more whole cycles at both ends and the update from v12.0.0 through the real start (running), the fixer's harnesses, the gate parts, the delta to the frozen head.
