Fix done: 5a3ab747995a996db629b302222dee339a4bdbb3

Group R13-ONE-ENGINE-END. Code: handoff-wip/r13-one-engine-end at that head, on R13-SEAM-STEP-KERNEL 4f22da566f (merged in) and main 4989674191. Main's tip 33fe6194ce merges without a conflict; it was not merged in.

Checks, all run by this seat in its own box at this head. The lead's server run had published nothing when this was written, so none of its figures are cited.
- Scoped list: 41 of 41 commands rc 0, among them features.py, every features_* file, entities, guard_pins, structure, card, optimality, edge, backtest, env_drift --all and --claims-only. Harness headers and the strict typing ruler passed.
- tests/setup_outcomes.py --curated-only: 30 houses, 0 failed.
- r13_step_kernel_equal.py against 4f22da566f: 0 of 76 houses, 0 of 28 second-source cases and 0 of 4 plans move; the nudge moves 76. Step time 0.97 to 1.03 of the base.
- env_drift --all 4f22da566f: no unclaimed drift, 57 scenarios.
- archscore dS +0.0000; no budget rises, one falls by 5.
- Mutants of every added site are pinned, none survives; 88 rows of deleted lines retired.
- prepr with PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES: rc 0.

Not run: tests/stress.py (left to CI), the full setup_outcomes, the full prepr. The red-check history of earlier heads was not read.

Who notices: houses with zone groups, as BODY.md's table says row by row. One row moves plans: several groups without a valve and without a buffer reading, by at most 0.2 % of a day's cost in the houses tried. Other houses: no plan changes.

Review: live findings F1, F2, F3, F5 repaired, F4 named in the body. The night findings of 2 January and every carry of the group are answered in BODY.md.

Open for whoever lands second: R13-SEAM-SOLVE-RECORD deletes make_sample while this change deletes _exchange_matrix; the body's carry says how to join them.
