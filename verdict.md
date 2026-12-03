Design review: revise d001a7074e49ab2374356ea8256a32aae75d2a0e shape-undecided

Reviewed at d001a7074e (design.md, orphan commit), judged against 17c0fdfc79. The note's base 69c36b4448 is an ancestor of 17c0fdfc79, 33 commits behind; `git diff --stat 69c36b44 17c0fdfc -- custom_components tests/stress.py` is empty, so its figures stand for this base.

Revise points
1. shape-undecided -- design.md:3 and section 4-6: the note decides no shape (its own status line), so there is nothing a fixer can start from. Fix wanted: run the section 6.1 probe (per-term gradient vs central difference along relaxed run 1's search directions, committed vs uncommitted plan, null control on 908956ba3c), name the term, and re-cut with one shape and the owning module it implies.
2. architecture-unsound -- design.md section 5: the owning seam is provisional and may move to an objective term's module; one owner per concern cannot be checked until point 1 lands. Fix wanted: the re-cut names the owning module at the base and confirms no new write path into dhw_charges / runs state.
3. class-open -- design.md section 5: open design refs claim the same functions and the note names none of them. `git grep` over refs/heads/design/* finds design/R11-DHW-CANDIDATE-STAGE (its design.md:43 claims `_relaxed_plans`, `_descent_pair`, `_commit_runs`) and design/R11-SEAM-solver-coopt (coopt_cost.py:22 rebinds `_relaxed_plans`; arms through `_co_optimize`). Fix wanted: the re-cut states for each whether it is in flight, and either non-overlap or an ordering (`after:`) so two designs do not claim one seam.
4. harness -- design.md section 6.3: the acceptance figures are carried snapshots ("<= 1640", "sweep evaluations under base"), and "base" is ambiguous (69c36b44's 43118 includes #3960's +1046 that this group dismisses). Fix wanted: state each threshold as an enumerator re-run by the fixer -- sweep_counts.py on the merge base and on the fix head, cmp_counts.py between them, and for the per-scenario bound the merge base with #3805's commit_charges call reverted -- plus the true-objective score per engaged scenario against the merge base.

Checked and holding
- Evidence branch: handoff/r11-nightly-reds-1203 carries no notes file; "Red 2" matches only dev/audit/rounds/round11/D13/s2/window.json. The note's report of that is correct; its bisect was re-run with carry 0's scripts.
- Every symbol section 3-5 names exists at 17c0fdfc79: optimizer.py (`_optimize_with_dhw`, `_solve_space`, `_relaxed_plans`, `_commit_runs`, `_resolved_runs`, `_co_optimize`, `_avoid_priced_switches`, `_combi_flux_exchange`, `_descent_pair`, `_space_scope`, `_optimize_space_only`), dhw_charges.py (`commit_charges`), tests/stress.py (`SOLVE_BUDGET_RATIO`, `SWEEP_BUDGET_RATIO`).
- Shape B is correctly refused (dearer plan on all 8 engaged scenarios, no justification under the brief); shape A correctly refused on call count. No budget raise proposed.
- Process state (d) via #3885, routed to round-end triage as the brief says.

Decisions routed (no revise points)
- decision: orchestrator -- #3960's +6..+53 % evaluations on */2z/space* (design.md section 2): the note dismisses it as another seam's (`_optimize_space_only`, #3881). Whether it gets its own group, and whether SWEEP_BUDGET_RATIO's margin holds with it left in, is the orchestrator's ruling.
- decision: orchestrator -- the brief's Red 2 evidence (CI series by runner class, why the gate missed it) is not on the named branch; supply it or confirm the note's re-run replaces it.
- decision: owner -- if the section 6 probe finds no shape that is both cheaper and not dearer in true objective, the remaining options (accept the cost via a budget raise, or a dearer plan) are a product trade-off the brief currently refuses; route it before a third note.

Seat tokens: not reported by the harness.
