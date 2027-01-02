Fix review: merge 5a3ab747995a996db629b302222dee339a4bdbb3

R13-ONE-ENGINE-END over the step kernel 4f22da566f (not reviewed again). The head did not move while I read.
No blocking finding.

## Findings

1. Note, older than this change: with two or more zone groups in a one-floor house, the form still refuses the valve's write target "flow" ("needs two zones"), while the cycle would write it. Seen alike in v12.0.0, 4f22da566f and the head; two floors are accepted. config_flow.py 2478 and 3755, modbus_prefill.py 252 ask `two_zone_enabled`, coordinator.py 5228 asks `several_zones`. The body lists the places left and misses these three. Carry: R13-NZONE-FORM
2. Note: the quarter rule's factor for the learned house loss (zone_learning.py 420, `params.house_heat_loss_scale`) can be deleted unseen: tests/features_model.py and the pins that cover the rule stay green. 1 of 400 random houses then learns a zone it should not. The factor is older than the change. Carry: R13-EMITTER-KNOWN
3. Note: the words for joining with R13-SEAM-SOLVE-RECORD do not suffice. See "The join". Carry: R13-SEAM-SOLVE-RECORD
4. Note: "one row moves plans, at most 0.2 %" is too narrow. Three rows of the body's own table move plans, each as the table says. Figures below. Carry: dismissed: wording only, to be put right in the body when the pull request is opened
5. Note: main moved to 4a56951fdb while I read. The step kernel now conflicts with it in tests/features_surface.py (two sections added at one place), and so does this head. With both sections kept in the kernel first, this head merges without a conflict and all 1273 pins and 1489 surface checks pass. Carry: dismissed: the kernel lands first and is resolved there

## The row that moves (several groups, no valve, no buffer reading)
- 12 houses walked two days, a new plan every 3 h, in a plant that loses 15 % more than the plan thinks. Cost after stored heat, head against base: mean -0.1 %, from -1.9 to +0.5 % (each the mean of two walks). A start 0.01 K warmer moves the bill by up to 1.5 % on its own.
- Cold hours under the floor: -0.14 to +0.10 Kh in two days. Starts: 2 fewer to 1 more. Nobody is worse off beyond the solver's own scatter.
- One plan alone moves more than 0.2 %: cost -3.0 to +5.5 %, its score by at most 0.6 %.
## The two other rows that move plans
- A group's own minimum, colder weekend night: 0.1 to 0.4 K cooler nights, day's cost -1.7 to +8.5 % (heat moves to dearer hours). A two-floor house with the same wish pays +4 to +5 % at both ends, so it is the solver's law. Only hand-stored groups have a minimum.
- Written flow to radiator groups at -16 C with learned emitters: coldest 15.3 to 18.5 C (loss 0.2 kW/K), cost +25 %. The nameplate house, a house told of floor heating and a slab group do not move.

## Everyone else
- 118 more houses of mine, whole plans and every published figure: 0 differ but for the solve clock. One and two floors, 1 to 5 groups, slabs, mixed emitters, slab around the valve, wood tank apart and joined, hot water, combi, second source, a cut-short solve, negative, flat, spiked and unknown prices, off hours, peaks, a stove, a low outlet. Control: losses one part in 1e9 larger move 97 of 97. Cooling is not planned by the solver, so no house covers it.
- 400 random houses through every reader the change rewrote: one zone and two floors differ only in the slab figure of a zone without a slab, which no plan or step reads. Groups differ only as the table says.

## Deleted names, stored values, downgrade
- 14 names are gone; no caller, test, tool or harness at the head uses one. No key was ever dropped from a stored zone group, so the new refusal of an empty unknown key meets no released store.
- Real coordinator, v12.0.0 to head to v12.0.0, with learned figures (house 1.2 at 200 samples, zone 1.3 at 80, lower floor 1.35 at 40): kept, and equal to staying on v12.0.0. v12.0.0 refuses a night under a group's minimum and runs the house without zones, with a warning; the form never stores one.

## Mutants and harnesses
- 26 mutants of mine over every moved rule: 24 killed, 1 cannot differ (a plant sends all slabs round the valve or none), 1 is finding 2. The body's two proofs repeat: PROOF, PROOF.
- The eleven new model checks all fail on the base's code. r13_group_level.py reads the same nine figures at both ends, as the body says.
- Earlier readings: "off" without a reason is repaired (seen in the real coordinator); the flow limit, the meter page and the join are repaired or named; the form's unread thermometers are carried. Not run: features_plan.py whole, setup_outcomes.py, the gate.

## The join (throwaway tree, record at e3455b4659)
Needed beyond the body's words: `tuple(map(tuple, zone_arrays(params.zones).conductance.tolist()))`, since the bare array fails strict typing; the same line in tests/profiles.py `make_sample`, which imports the deleted function and breaks both suites without a merge conflict; and the two checks that call `emitter_learning.make_sample` (features_model.py, guard_pins.py) pointed at that helper. Then 1242 model checks and 1294 pins pass.

Decided in the owner's place: finding 1 does not hold the merge; it is older, released, and has an owner.
