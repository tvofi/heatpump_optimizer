Fix review: blocked 145018f7004e16daae0ccbbf437614e32c9e4591 architecture-unsound: a pull request that only moves recorded_at back passes every check, and once it is on main it raises the cap in force for the next pull request

Round 3 of #4849, a delta review: `git diff 80d94119 145018f7` and the findings of the block at 80d94119ea65f630997a2ce6c6a209600090c0c2 (`probe/rev-4849-aced0ca6`). Its three items are resolved as they were stated. The block below is what is left of the first one.

pending-ci: gate. Both CI runs at this head (51388780704, 51388803716) were cancelled.

## Block

**The rollback of `recorded_at` still loosens a settled row, one merge later.** `unsettled_caps()` now takes main's `recorded_at` at the merge base as the judge of what is settled. That closes the edit inside one pull request. Nothing checks the value a pull request leaves for main, so the same edit works in two steps (`ev/two_pr_sim.sh`, `ev/two_pr_sim.txt`):

1. PR 1 changes one line, `recorded_at`, back to 40e513eea4ca, the parent of the commit that landed `module_excess_loc`. `tests/structure.py`: rc 0. `budget_raise_gate.py`: rc 0, "the diff raises no cap".
2. PR 2, on a main that has PR 1, adds 260 lines to `optimizer.py` and changes no number. `tests/structure.py`: rc 0, `ok module_excess_loc 21779 <= 21779 [landed at 59b17e97ae1b, not re-recorded since; the table says 21519]`. `budget_raise_gate.py`: rc 0.
3. Control, PR 2 without PR 1: rc 1, `FAIL module_excess_loc 21779 > 21519`.

The cap stays loosened for every later pull request until someone re-records. Before this change `recorded_at` had no effect on any cap, so the path is new here, and it contradicts the body's "`recorded_at` alone moves no cap, in either direction". The merge driver never moves the field backwards, so this takes a hand edit; the last round's block was a hand edit too.

To clear it: refuse a table whose `recorded_at` is not the merge-base table's or a descendant of it. Add both steps to `unsettled_row_self_check()`: PR 1 is refused, and the cap is unchanged after it. The body's census of 300 commits would then hold for main's own value as well as the branch's. Carry: R12-RATCHET-LOCAL-ROWS

## Prior findings

1. Resolved as stated: within one pull request the rollback moves no cap (`ev/caps_sim.txt`, second line). What is left is the block above. Carry: R12-RATCHET-LOCAL-ROWS
2. Resolved: `python3 -I tests/throwaway_git.py --check` is rc 0 with 0 sites refused. The self-check builds its repository with `throwaway_git_init` inside `throwaway_git_environ()`, and `tests/closures.json` lists the helper. I read this part and did not repeat the `GIT_DIR` measurement. Carry: dismissed: resolved at this head
3. Resolved: the `SEAM_MAP_FILE` mutant is killed by `a revision is measured with its own seam map`. Carry: dismissed: resolved at this head

## Evidence

- RESULT `unsettled_row_self_check()` at this head: 58 checks, 0 failed.
- RESULT mutants, 2 of 2 killed (`ev/reviewer_mutants.txt`): the branch's `recorded_at` deciding again, 5 checks fail; the seam map not switched, 1 check fails. I did not repeat the body's other 49.
- RESULT caps in force: none differ from the table with the table as it is; with PR 1 on main, `module_excess_loc` has 21779 in force against 21519 recorded (`ev/caps_sim.txt`).
- The simulations and mutants are mine, not a finder's. The group names no finder harness.
- No claim file, `VERSION`, manifest, notes or budget value is in the diff.
- Not run: `tests/entities.py`, the gate, the round 1 simulations, the census of the other ten budget tables, archscore.
