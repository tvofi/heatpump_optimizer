Fix done: e803a8d39c4501b571c394154faa886718d260a3

Group R13-EMITTER-KNOWN, built on `handoff-wip/r13-learn-evidence-wip` at 6073032f7b with `handoff-wip/r13-repairs-joined` at c30f79a4c5 merged in. Design a0d1ee4bdd in its "at once" form. Code: `handoff-wip/r13-emitter-known`. Body and title: BODY.md, TITLE.txt here. Evidence: ev/null.py (384 houses on two trees), ev/steps.py (step accuracy).

## The brief's parts

- One rule, a value with no samples gives way: met. COP, solar, buffer and hot water by R13-SEAM-LEARN-EVIDENCE's `taught`, emitters here; each has a check.
- First figure of every emitter kind from the house's own loss and design temperature: met, taken where it is the weaker of the two (the design's second round).
- A floor for the supply temperature that emitters can use: met by the weaker start, which asks for the water the emitters need, and by the written ceiling for groups. No separate floor constant.
- Claim the direction: done, nine goldens (`tests/golden/claimed_drift.txt`); six may-drift entries suspended in the stamp's form.
- The return reading goes to its own loop and the form asks which: met.
- `duplication_copies` and `params_over_10`: see the score line in BODY.md; no rise.

## Design review, its notes

- Settlement check: explained and held. It failed on coarser steps, which are gone; the check stands as on main (live review E1, confirmed: -0.2466). Carry: dismissed: cured here
- "The ceiling never lowers what the nameplate figure asks" is reversed: stated in the check and in the body. Carry: dismissed: stated here
- `valve_ua` of a house without a valve whose fans stand still keeps the base's sum; a check holds it. Carry: dismissed: met here
- A value with no count is kept, a seed is exempt: both as the count rule's owner has it. Carry: dismissed: met here

## Found in review and on the way, cured here

- E1, a check weakened for a fault that was gone: the base's form is back. Carry: dismissed: cured here
- E2, a loss learned on the old figure paid twice after the update: its count starts over once. Carry: dismissed: cured here
- Beside E2 and not in the design: where the emitters match the rating, the loss learner took the extra heat for a better house and learned 0.51 for 1.5; the coldest room fell to 16.8 °C under a minimum of 18. The loss is now read from the tank's own balance, and comes out right in every case tried. Carry: dismissed: cured here

## Open

- Without a tank probe there is no such balance: 0.71 for 1.0 and 0.2 K under the minimum after five days, where the emitters match the rating. By the rule of 24 December this is named, not hidden: the house held its minimum before. Carry: R13-NZONE-ROOM-LAW
- The savings' thermostat on a slab fed around the valve lets that floor rise to 23.6 °C, so the saving reads too high where the emitters match the rating. Carry: R13-NZONE-ROOM-LAW

## Decisions waiting

- pending owner confirmation: hotter water at once, or over some days. Built at once. Carry: R13-EMITTER-KNOWN
- orchestrator: the roster edge `after: R13-SEAM-LEARN-EVIDENCE` is still missing. Carry: R13-SEAM-LEARN-EVIDENCE

## Departures

- No golden `valve_floor_fits_pump`: only the canonical environment may record one. A check plans both houses in one process instead. Carry: dismissed: checked in process
- `REFERENCE_BASIS` 7 to 8 was not in the design. The savings' thermostat runs on the same emitters, and the digest check demands the step. Carry: dismissed: met here
- The step count keeps the rating's bound; not in the design. Carry: dismissed: met here

## Order of commits

The last commit holds coordinator.py (three lines) with slab_seed.py, whose arguments they follow.

## Must follow if the predecessor moves

`emitter_learning.load` (`taught`), `thermal_learning.observe_valve_shift` (the defrost window), `zone_learning._apply_replay_open`. Carry: R13-SEAM-LEARN-EVIDENCE

## Runs on the final tree

Each script of the scope was run alone, side by side with others, not through one call of `tests/run.sh`.

- Green: features, features_model (1288), features_plan, features_surface, features_dhw, features_actuation, features_cycle, features_inputs, guard_pins (1283), entities (3535), physics_metamorphic, backtest, config_flow_steps, golden, structure, edge, setup_check, validate, finite_boundary, optimality, boost_drift_replay, boost_duration, block_duty, debug_collect, deployment_shape, frontend, manual_plan, md_tables, open_meteo, plan_view, card, card_drift, solar_alignment, assistant, wood_advisor, arch_score_head, stress (139). `env_drift.py --all`: 57 fixtures match with the claims.
- Red, and red on the base too: class_ratchet (P7), typing_ruler, cycle_lane, doc_claims (comment ratchet), harness_headers (`r13_learn_evidence.py`). BODY.md, "Red checks", answers each.
- Not run to its end: arch_score.py, the score's own calibration, stopped after 35 minutes beside other runs. `score.py --diff` on the base: dS +0.0000 NULL.
- Ran on the last tree: features_model, guard_pins, harness_headers, cycle_lane, doc_claims, arch_score_head. The others ran on trees at most four merges or comment edits older; what was merged since is two lines of coordinator.py and one test row.
- Mutants: 0 left unpinned of those this change adds. Closures: re-recorded for features_model, 212 files, all listed already.
- `tests/closure.py no-copies`: none.

Red history was not read here: the body lint has no access to it in this environment.
