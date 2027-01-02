# State, fix-r13-solve-record
Base: refs/heads/handoff-wip/r13-comfort-money-wip at 6b675afc88 (main 4989674191). Code: refs/heads/handoff-wip/r13-solve-record-wip 7638c5c400, five clean commits on that base; not yet handed over.
Done: the whole group and its seven findings; live review F1 to F7 answered in the code; every changed line's mutant pinned (0 unpinned; the decisions of a solve on its record are in tests/guard_pins.py, which takes 40 s); structure budgets recorded (two rows fall); archscore dS +0.8074 IMPROVES; mypy clean; the predictions of ci_predict clean.
Passed on earlier trees of the same code: features 6453, features_plan 723, features_model 1227, features_surface 1479, entities 3535, optimality 116, arch_score 660, doc_claims 493.
Running: the scoped gate on 7638c5c400 against the base.
Measured again after the base moved: houses, goldens, outlets, peaks (the moves since 9942c8099f are pins, docs and tests).
F5: the emitter houses carry the option's words now ('radiators'), so a slab upstairs over radiators moves too: the houses are counted again after the gate.
The three checks and two harness reads of live review F8 are in F8.patch on this ref (patch -p0 from the root), proven against their mutants; they go in after the gate.
Next: the gate's result; houses and CPU on a quiet box; body; prepr scoped; handoff.
Ruled out: the second continuation (`_with_group_continuation`): R13-SEAM-OBJECTIVE alone. params_over_10 rest (3): R13-STEP-INPUT.
Edits coordinator.py: none.
Merge facts for the branches beside this one (from the second reader, checked by reading):
- R13-STEP-KERNEL 696222f63b: valve_store.py direct_limits: the kernel's lines without `held` and without `ceiling = ceiling if held else np.inf`; tests/closures.json: both harness lines; tests/structure_budgets.json: record again. This branch's bit-equal claims were measured without the kernel.
- R13-ONE-ENGINE-END 1bd25d5d7f: emitter_learning.py: neither make_sample nor _exchange_matrix survives; build_cycle_sample passes exchange_kw_per_k=tuple(map(tuple, zone_arrays(params.zones).conductance.tolist())); their check goes through build_cycle_sample (tests/profiles.py has a make_sample for tests).
- The speed branch 10b2321257 owns how starts run: its lockstep.side_by_side takes the place of this branch's inline `shared_memo is None`, which only carries the base's rule (a wide solve in turn on one memo). `_Descents`, `free_batch` and the second memo stay removed.
- On kernel + engine this branch's claim of cool_rainy_summer is stale (the golden does not move there) and narrow_band moves unclaimed: tests/golden/claimed_drift.txt has to be taken again on the merged tree. tests/profiles.py make_sample reads _exchange_matrix, which the engine deletes: zone_arrays(p.zones).conductance takes its place. (Second reader's measurement at 7e852f6f08, not repeated here.)
