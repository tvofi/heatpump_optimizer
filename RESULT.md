INCOMPLETE

Live review of R13-ONE-ENGINE-END, its own commits only (base: the step kernel at 10023b669a). Read up to 41998fb9ce; the runs below are of 6027a2632f to 9303359c10, whose production code is one and the same. Findings in FOUND.tsv, the probes that show them in probes/.

Findings: one sent (F1, blocking), corrected at 6027a2632f before any freeze, settled by my own run. None open.

Which kind of house gets another plan
- 744 kinds of house (one zone, two floors, zone groups stated by hand or saved by the form, over one zone and over two floors, one group without heat, six kinds of tank and valve, with and without hot water, with and without learned figures), base against head, equal to the last bit: one step, a batch of steps, the steady house, the set-up, the capped step, the valve's figures, the zone splits, the quarter rule at 24 tank temperatures (p3_houses.py, p5_more.py). 124 whole day plans equal.
- Another plan, as meant: a group with its own minimum and a night target under it. Own minimum 19, own night 18.5: 19.0 at every allowance before, now 19.0 / 18.5 / 18.5 / 18.5 at an allowance of 0 / 0.5 / 1.5 / 3 K. Groups without a minimum of their own, groups the form saved, and day targets do not move (p5_more.py night).
- Another first plan after a start, to be named in the body: zone groups over one zone, no valve, and a tank nothing reads. The tank starts at 20 degrees and assumed, as with two floors, where it started at the constructor's 40. With three groups and 35 l: cost of the day 25.43 before, 25.48 now, 25.35 from a tank read at 33 degrees (p8_first_plan.py). One plan per start, and no house is worse by more than that.
- No plan moves, only what is learned or shown: groups over two floors book the engine's loss in the emitter learner (upper + lower); a zone set to lose nothing leaves the house the total it measured; battery view and the day's refusal of groups on the groups' own masses and losses (52 wrong figures at the base, 0 at the head).

Does anything still read the removed way
- Stores: learned emitter strengths, level and splits of v12.0.0 and of the base load with the same meaning (p1_learner_store.py, p2_reanchor.py); every pair of 17 configurations, each with two learned levels, gives the same house loss after the change at base and head (p5_more.py edits).
- Replay and learners: a replay with every thermostat shut takes only the tank's standing loss where emitters are learned (0.19 K in an hour), as at the base (carry #47).
- Caches: 5496 single changes of a house's figures with the old house cached, none gives stale circuits (p6_cache.py).
- Services, card, diagnostics, tools, tests, dev: no reader of a removed name by search and reading.

Tests
- The seven new checks of features_model.py, the night check of features_plan.py and the new refusal row of features_inputs.py are red on the base's code; the first two are green at the head (p7_drive.py), the third is still to be run there.
- 59 one-line mutants of the group's own lines: 45 killed by its own checks and the pins of batch e alone. The other 14 are being tried against the full scripts.

Solve time: -3.0 % to +1.7 % processor time over six houses, calls -1.2 % to +1.0 % (p4_time.py).

Left: whole cycles of the coordinator at both ends (p9_cycles.py), the finders' and the fixer's harnesses, the gate parts, the coordinator commit that is still to come, the carries in the body.
