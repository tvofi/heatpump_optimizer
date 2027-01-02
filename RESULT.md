Fix done: 4e684befd1fe389da9aeb944b882b115f7b3a273

Group R13-SEAM-SOLVE-RECORD, ADR-R13-005. Code on refs/heads/handoff-wip/r13-solve-record, four commits on refs/heads/handoff-wip/r13-comfort-money-wip at 6b675afc88. BODY.md and TITLE.txt here.

Decision: the group may open as a pull request after v12.0.1, behind the comfort-money branch it stands on. It merges with main at 4a56951fdb without a conflict; the two ledgers main and it both move (structure budgets, closures) were merged by their drivers and not run again there.

Closed: #5119, #5198, #5222 (the space solve's own fallback; an objective that raises at every point still ends the whole solve, which its caller reports as the same failure), #5259, #5348, #5408, #5486.

Not met, by measurement, of the rest of P08 and P09:
- the lifted first descent (`_Descents`) stays. Without it a mild house's warm solve takes 2 to 13 times the solver work for the same plan; tests/stress.py refuses that.
- the store of COP columns stays. Without it a hot-water solve with a priced stop makes 1.18 times the production calls; the checks of R13-STRESS-GUARD refuse that, this tree's own do not see it.
- the second continuation stays, as the plan gives it to R13-SEAM-OBJECTIVE.
Raising either limit is not this seat's. No budget is raised; class_excess_loc and module_excess_loc fall.

What a house gets:
- 18 of 134 houses move over 12 h, all of the kinds named; none has a higher objective. 0 of 50 goldens, 0 of 96 houses with a low supply ceiling.
- a bill on several hours whatever the day: 1.69 lower in the mean of 128 houses, 71 better, 10 worse, every one of 16 kinds better in the mean. The fix as #5259 words it made such houses dearer (the live reviewer's F2); plans are ranked by the bill and descend on the smooth form in its place.
- speed: no change that can be told from the base against itself. With R13-STRESS-GUARD f6e6776b98 merged into both sides all 158 checks of stress.py pass.
- architecture score: dS +0.8074 IMPROVES; params_over_10 6 to 3, duplication_copies unchanged.

What ran:
- the scoped gate (39 scripts) at 0ab745bec3: 38 green; features.py had one red check, its own meter of one-plan simulations. It was corrected in that file alone and features.py ran again whole: 6453 of 6453. This head is that tree.
- structure, no-copies, mypy strict, ci_predict's arms, prepr.sh scoped (the code steps were skipped, as ruled): green. The red history of earlier pull requests was not read here.
- mutants: 0 unpinned (mutation_table.py --max 0). Pinned with tests/guard_pins.py and the quick scripts, all on this box; no run of the lead's servers is used. Their suite run was for 7638c5c400, which this head replaces.
- live review F1 to F8 and the carry of 2 January: answered in the code or under Forward-carry in the body.
- coordinator.py is not touched.

Merge facts for the branches beside this one (from the second reader, checked by reading; `_Descents`, `free_batch`, both memos, run_in_order and `held` are as the base has them):
- R13-STEP-KERNEL 696222f63b: valve_store.py is this branch's base again, so the conflict in direct_limits is gone; tests/closures.json: both harness lines; tests/structure_budgets.json: record again. This branch's bit-equal claims were measured without the kernel.
- R13-ONE-ENGINE-END 1bd25d5d7f: emitter_learning.py: neither make_sample nor _exchange_matrix survives; build_cycle_sample passes exchange_kw_per_k=tuple(map(tuple, zone_arrays(params.zones).conductance.tolist())); tests/profiles.py make_sample takes the conductance from there too; their check goes through it.
- The speed branch 10b2321257 owns how starts run: lockstep.py is this branch's base again; in optimizer.py take its side of _multi_start_minimize.
- narrow_band moves on kernel + engine without a claim (second reader's measurement at 7e852f6f08, not repeated here); this branch claims no golden.
