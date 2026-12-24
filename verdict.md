Fix review: merge 96442c21724227d5c84905636690d5a3038d10d1

pending-ci: gate

Seventh review of this change, a delta. 060eeb51 had a merge verdict (`probe/pre-4854-060eeb51-local`); this head is that one plus a single merge of main 9f4fa043. It needs nothing from the #4855 step.

## The merge

- One conflict in production code, in the `finally` of `_async_update_data` (`ev/resolution.txt`). Main's #4872 clears `_refresh_task` after the awaited disinfection follower; this change adds an awaited hand-back. The resolution hands back first, then follows, clears the handle once, and only then takes a trailing refresh. That is right: both awaits run while the handle still names the running cycle, so an unload that cancels it reaches them.
- `tests/features_cycle.py` gains one check that reads the handle at each of those steps. I put the clear back above the hand-back: the check fails, with the handle unset at both awaits (`ev/features_cycle_mutant.txt`). Unmutated, the script passes 10 of 10.
- The change's other lines are those reviewed at 060eeb51. `tests/structure_budgets.json` differs only by main's new values; no row is above main's.
- Main removed no function or class in these files that this change still names.

## Measured on this head

- `n_stale_step_actuation.py`: 25 seams, record 26.
- D5 comment units, by the scopes this head carries: s2 4385, s7 4463, s10 3999, all under 4500.
- It merges cleanly with main 9f4fa043, with #4871 (1d8f7cf7) and with #4843 (197f4dc9). It conflicts with #4855 (b4f24832) in `tests/features_cycle.py`: the second of the two to merge needs a new head.

## Not run

- `tests/structure.py` and `tests/class_ratchet.py` as a whole: started here, not finished on a loaded machine. pending-ci: gate
- `tests/features_actuation.py`, `tests/features.py`, `tests/features_plan.py`, `tests/entities.py`, `tests/stress.py`, the mutation proofs, the golden drift run and the architecture score at this head. pending-ci: gate

## Findings

- Note: merge-order: the branch `handoff/r12-seam-test-barriers-r2` plants its checks on lines of `_actuate_plan` and `_async_step_tail` that this change rewrites; whichever lands second re-anchors them. Carry: R12-SEAM-test-barriers
