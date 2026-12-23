Design review: approve 394865fc34a43a893d557910af67f0d437c3e8f5

- Reviewed: `design.md` at `394865fc34`, as the delta from `781b4e5dc1` (approved at `design-verdict/R12-SEAM-plant-laws` `a7fb22084c`): the section "Delta: a start above the ceiling" and `proto/spike.patch`. The dispatch named `602988bed8`; inbox command 1 moved the review to `394865fc34`, which differs from it in one evidence line.
- Base read: `a585cd63b7`. Line numbers are at that sha; paths are under `custom_components/heatpump_optimizer/` unless given in full.
- Read, not run: every count below is the note's own unless it says otherwise. Token count: not reported by this harness.
- This verdict closes no earlier revise point: `781b4e5dc1` had none open. Outside the new section only two citations changed. Its carries dr1-1 to dr1-5 and dr2-1 to dr2-7 stand.

## Checked and holding

- Finding: the solver-work section of `handoff-body/r12-fix-4859` names the six scenarios and the cost the delta removes. The law of #4650 is unchanged in every score and in the shipped plan.
- Seam: `valve_store.direct_limits` keeps the bound and `optimizer.py` decides when a descent lifts it. Nothing writes into another module's state.
- Scope of the lift: only the batch takes the flag, so the scalar walk, the published plan and the re-solves of committed runs (`_resolved_runs`, `optimizer.py:639`) stay under the law. Both `_relaxed_plans` descents and the space-only solve pass the lifted batch; these are the only three production callers of `_multi_start_minimize`.
- The check at a run's end compares a batch row with the scalar objective, bit for bit. That rests on the #97 contract, and a mismatch falls back to the law, so an error there costs time and never a wrong plan.
- The memo is replaced at the switch, so no lifted value is served to a run under the law.
- Siblings: the open designs that touch these functions are R12-SEAM-solver-objective (dr3-5) and R12-NZONE-PHYSICS, which already re-reads this group's merged diff.

## Notes for the fixer

1. Must be built: the spike makes two existing checks compare the batch with itself. `tests/optimality.py:181` and `:249` strip `batch_objective` so that the control solve uses scipy's own differences. The spike's call still carries `free_batch`, and `_Descents.__init__` picks `free` whenever it is given, so the control descends on the batch as well. The note's "exit 0" for that suite therefore does not show the #97 identity which the latch relies on. Lift only where the law's batch exists (`law is None` gives `law`), and add a check that a multi-start given no `batch_objective` makes no batch call. Then re-run the suite: with a true control, a start over the ceiling could make the two paths differ. This is a carry because one condition cures it and the design's shape does not change.
   Carry: R12-SEAM-plant-laws (item dr3-1)
2. `direct_excess_kw` (`valve_store.py:201`) returns NaN at an infinite ceiling: `over` is minus infinity and is multiplied by a false comparison. Only the certificate at `thermal_model.py:4587` and `:4635` keeps a lifted batch from calling it. Make the lifted case safe in the law or its caller, or pin that a lifted batch refuses exactly 0 and stays finite, on one and two zones with heat far over the ceiling.
   Carry: R12-SEAM-plant-laws (item dr3-2)
3. The uncured case is a cost users can meet: a two-zone summer house without hot water at a 28 to 36 C heating flow takes 4 to 11 times main's steps. The note gives ratios only. Put the absolute steps, beside the heaviest stress scenario's, in the pull request's owner section, so that the cost is seen at the merge.
   Carry: R12-SEAM-plant-laws (item dr3-3)
4. The move to `fd_gradient.py` needs more than the budget paragraph lists. The mutation ledger holds rows for `_batch_fd_gradient`, `_fd_steps`, `_fd_rows` and `_fd_divide` under `tests/mutation_ledger/killed_by/optimizer.py/`, and two `_fd_steps` rows under `survivor_triage/optimizer.py/`: re-key them to the new file. Name the new module in the body's file list, as decision (b) asks for each file outside the roster. Keep the `_batch_fd_gradient` name bound in `optimizer.py`, since `tests/features.py`, `tests/stress.py` and `tests/optimality.py` read or patch it there.
   Carry: R12-SEAM-plant-laws (item dr3-4)
5. R12-SEAM-solver-objective plans a per-descent cache inside `_relaxed_plans`, around the two calls this delta edits. The lifted batch depends on nothing outside its key, so the cache stays valid; the later group re-reads the earlier one's diff there.
   Carry: R12-SEAM-solver-objective (item dr3-5)
6. The spike's docstring says that equal values mean the plan "holds no refused heat". Equal values show only that refusing it changes no cost, for example in a room inside its band at the horizon's end. Word it that way, or read `refused`.
   Carry: R12-SEAM-plant-laws (item dr3-6)
7. `tests/stress.py` on the spike has 1 of 133 red: the whole-sweep CPU ratio, 72.44x against a 68.54x budget, read beside other suites. The note asks for it alone, and that reading is owed before the handoff. This approval does not cover a raised budget.
   Carry: R12-SEAM-plant-laws (item dr3-7)
