# State of fix-r13-notices

Code: handoff-wip/r13-notices-wip at 1583977787ccab4f2646a3b79072bd9b9f1da21f (main 33fe6194ce merged). It is 8199faf10d, the squashed group, plus "wip" commits for the live review.
handoff-wip/r13-notices still points at 8199faf10d, which the live review answered with N1 to N13: do not hand that one in.
The first commit of the group, 4feb0aa9b3, holds D12-s2-78 alone and must stay its own commit.

Done
- All ten findings, each with a test in tests/features_surface.py. Registry rules disinfection_runs and notice_registry_write in tests/entities.py, the censuses in tests/features_surface.py.
- N13 (the three latched notices judged by memory that a second restart loses) is built: issues.settle judges them by their latch in every cycle. A check in tests/features_surface.py holds it. The review's p_adopt5.py was not on its ref yet, so it has NOT been run: run it first.
- The live review's N1 to N12 and its notes a, b, c, e, f, g, each built and tested. Its probes (probe/pre-t-review-r13-notices) were all run at 5ed1a4ee2c, before N13's change. Every row reads as wanted but three, which are the probe's own set-up:
  - refused-swapped raises by hand without the entity_id the production text always names; with it the notice goes at +2;
  - refused-no-tank sets a 0 l tank, which the form does not allow (50 l at least) and which does not switch hot water off; refused with hot water switched off goes at +2;
  - p_unplanned "turned Off" sets an option that does not turn the optimizer off; with the mode stored as Off p_keep shows it gone.
- tests/structure.py passes with no raise against main: class_excess_loc 13936 to 13931, module_excess_loc 16625 to 16616, the rest equal.
- Green at this production code: features_surface (1508 checks), typing ruler, structure, notice_lifecycle.py.
- A full round was green at 8199faf10d. It does not count for this head.

Open runs, ended with this session, no result
- pins: 49 unpinned sites, no stale one.
- tests/features.py: the run at 5ed1a4ee2c plus the pin clean-up had two red lines when it was ended (the switch with no state, the learner-feeder census), both expectations of the tests. Both are corrected, and the two blocks pass when run alone. Nobody has read the script to its end on this code.

Next
1. cd to a worktree of the branch: PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base origin/main --pin-killed --jobs 3 --scripts tests/block_duty.py,tests/guard_pins.py,tests/features_surface.py,tests/features_dhw.py (about an hour; then the same with --max 0 and no --scripts). A survivor needs a check.
2. The whole suite once on that tree; the slow ones are features.py, features_plan.py, entities.py, arch_score.py. tests/cycle_lane.py has about 7 calls to spare in winter/1z/space (by a profile of that label, the lane itself has not run on this head): any new call per cycle is a red.
3. python3 tools/audit/archscore/score.py --diff origin/main, not taken since 8199faf10d (dS +1.0014 there).
4. dev/audit/harnesses/r13_notice_house_null.py --before <main> and notice_lifecycle.py at both ends.
5. Squash the wip commits over 8f386ae630 into one (git read-tree of the final tree), merge newest main first if it moved.
6. mutant_run.py --probe on repairs.py's clear_issue line and the learners' start in coordinator.py (both were PROOF at 8199faf10d), cmd python3 tests/features_surface.py.
7. Fill BODY.md's @ marks, run prepr.sh scoped, push handoff-wip/r13-notices, RESULT.md with Fix done.

Known limits to name in the body
- solve_failures and solve_worker_fallback handed to a second entry whose optimizer is Off stand until it solves.
- A house with a tank sensor and a cycle of its own that fell short keeps the unreachable text it was handed; its own next good cycle clears it.
- Two pumps: a cut-off cycle's notice (unreachable_moved) handed to the other house stays until that house's next good cycle.
- plan_audit.py compare reads change coupling 6785.6 to 6852.2 per 100 merges, from one merge that touches many files; the other four measures hold.
- #4746 stays open: D1-s3-02 (#5180) in R13-SEAM-FEEDS holds what is left.

Ruled out
- Ids scoped only where two entries exist: the id would change when a second one is added.
- Typing hass in setpoint_check: refused by the plan.
- A per-cycle question whether the install measures a COP: 36 calls a cycle; the load asks it.
- The silence watch in notifier.py: tests/features.py holds that coordinator.py names no notifier.
- Judging a kept pump_write_ignored by all slots or by the record: a cleared slot and a silent switch without windows then hold it for good. It is judged by the entity it names.
