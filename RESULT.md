Fix done: 9986782d2111aa33ce0067bbc3bf82b259caead0

R13-NUMBER-DOOR. Code: refs/heads/handoff-wip/r13-number-door. Body and title: BODY.md and TITLE.txt beside this file. Merge base 4989674191; main has moved by one merge since (#5799) and joins without a conflict.

## Findings

All nine are closed: D1-s3-76, 77, 86, 87, D10-s3-01, D2-s2-73, D7-s3-77, 78, 80. Issue #3757 is named with Refs, not Closes: the list of issues the roster means to close omits it, and its class still lists 35 places.

Both points of the night's carry are fixed in this head: the class record (P1 35, P2 31) and the positions of `apply_topology`.

Not met: `scenario_offer.py` still converts the recorder's hourly statistics by hand, as on main, and the check does not see a read of a statistics row.

## What was run, and on which head

The scoped gate selects 43 scripts. Each passed, but one at a time: `tests/run.sh` was started once on an earlier head, stopped partway, and never completed as one piece.

- On this head: entities, doc_claims, class_ratchet, finite_boundary, guard_pins, features_surface, cycle_lane, structure, harness_headers, card.mjs, card_drift.mjs, md_tables.mjs, env_drift (all 57 fixtures the same as main), stress (139 checks). Also the null control, the damaged documents, archscore (dS +0.0007 IMPROVES) and prepr with PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES set (rc 0). The body gained its section of review points after that prepr; `--body-check` passes on the published text.
- On e6b64bf0, which lacks only the finite test on positions, its rows, and the class counts: features, features_plan, features_inputs, features_cycle and the rest of the list.
- On the commit before that, which also lacks two rows of the mutation ledger and nothing else: features_actuation, features_model, features_dhw, assistant, config_flow_steps.
- golden.py was not run by itself: env_drift stands for it, as in the gate's drift mode.
- The two mutation proofs were taken on an earlier head. No line added at this head is unpinned.

## For the reviewer

- Three expectations were changed in existing tests. tests/features.py: a switch-price pair with text in one direction now reads zero for that one alone; a tariff window whose sum is infinite restarts with no samples. tests/assistant.py: a NaN is refused as "wrong-type".
- The body lint's read of the red history was skipped on this box.
- The event loop's call count stands at 13562 of 13606 in the tightest case.

## For the merge

- R13-ASSISTANT-REMOVAL goes before this group, or the check's list of its sites has to stay.
- R13-LEARNER-LAWS extracts `_stored_leads` and `_stored_pending` in accuracy.py from the same lines; its imports in curve_learning, draw_range and snapshots meet these too. Keep these bodies: theirs raises on a bad figure.
- The check will refuse hand-written reads now on the branches of R13-LEARNER-LAWS, R13-MESSAGE-PATH, R13-HELP-PAGE and R13-SETTINGS-TABLE. The body carries each.
