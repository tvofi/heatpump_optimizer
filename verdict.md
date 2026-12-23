Fix review: merge 19aaa981c9fcacf3961a2dead26633559e700869

Second review: a delta from the block at 69d561b4f4270b7181dc5a446749ea82dfa682ca. pending-ci: gate.

The head was read on `handoff/r12-harn-d15-inputs-r2`. When this was published the pull request itself still stood at aea9c5549a56811615a936bce65be300f09cb12a, an ancestor of this head. The verdict holds for the pull request once this exact commit is pushed to it, not for the older head.

## Prior findings

1. Restarts before the window (class-open): resolved. `cold_restarts_in_window` keeps the instants in `[start, end)` inside `run_fixture`, so every window mode takes it. My own runs of the command line over 01:00Z to 02:00Z (`ev/windows.txt`):
   - 23:30Z the day before: 0 lines (the first review measured 1).
   - 23:30Z, 00:15Z and 01:30Z: 1 line, at 01:30Z (was 3).
   - 01:00Z, the window's start: 1 line at 01:00Z. 01:07Z, between cycles: 1 line at 01:30Z.
   - 01:45Z, 02:00Z and 03:00Z: none replayed, and 01:45Z named as not replayed.
   - Null control, a reload at 01:30Z: no line.
2. The print in `main()` was unguarded (mutation-vacuous): resolved. A check now runs the command line and reads its output; deleting the print fails it.

## Mutants

Five one-edit mutants, judged by the four `cold_restart_checks` rows and the new command-line check (`ev/mutants.txt`): print deleted, no lower bound, no upper bound, handover kept, and the not-replayed list emptied. All five fail at least one check; the unmutated tree passes all five checks.

## Checks

- The merge of main left the branch's own diff to tests, tools and policy unchanged. `D15.md` is as the first review read it.
- It merges cleanly with main. `rules_sync.mjs --check` ok; `checkBudgets` returns 0 findings.
- Not run: `tests/entities.py`, `tests/features.py`, the full `policy_lint.mjs`, `env_drift.py`, archscore, the full gate, and the body's other mutants.

## Notes

- Note: round 11's row scan needs a real bundle, which is not in the tree, so it was not run here either. Carry: dismissed: the bundle stays with the D15 local seats, as the body says
- Note: `dev/governance/dimensions/D15.md` is policy, so the owner's approving review is owed at the merge. Carry: dismissed: the body states it
