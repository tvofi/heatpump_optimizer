Fix review: merge a83ac26029bc30bbccfb6e487260f54efc9e2fa9

pending-ci: gate

The delta from 30693f3bc6c3, where this verdict was first given, is three entries in `tests/closures.json`: `features_cycle.py`, `features_dhw.py` and `guard_pins.py` now list `silent_mode.py`. No other file changes, so all below stands as measured there.

The production code was read whole at 74bd407a788c. This head changes the same production lines against batch B 4623d0edbe48, which it contains, except for one rename.

## Read and measured

- **The rename.** `duty_legs.under`, which `tests/closure.py no-copies` refused at 5513bd872edb, is now `short_of` in `duty_legs.py` and `duty_switch.py`. The scan passes at 30693f3bc6c3, and so does `tests/structure.py`; the two budgets it moves go down.
- **The merges with batch B.** Two test files conflict, `tests/features_inputs.py` and `tests/features_surface.py`. Both sides are kept, and nothing in production was resolved by hand.
- **The reuse of a finished descent** (`ev/memo.py`, at 74bd407a788c): all 50 golden scenarios solve to identical results with and without it.
- **The away day.** The reworked check now covers a combi tank too. A plan 1 K short of the disinfection temperature fails it on all four setups.
- **The hot-water breach at 23 C and a price of 0.5 to 1.5** is the same on this change as on its base, in all 12 cells of my scan. This group neither causes nor cures it.

## Notes

- Finding: #4871 adds a memo of finished descents as well, one level above this one's. They merge without a conflict, so nothing will flag that two mechanisms do one job. The one that lands second should drop its own. Carry: dismissed: goes to the batch that joins this group with the tank-credit pair
- Note: the body I found, `handoff-body/r12-fix-solver-dhw-legs`, is the first round's. It names 74bd407a788c on base c8e0dd05b9a1, and its figures are from there. A true one is owed to the batch that carries this group. Carry: dismissed: paperwork, owed in that batch's body
- Note: the solve time against the base is not measured by me; a comparison is queued. Carry: dismissed: the coordinator's rule that a small speed loss lands and is repaired after
- Note: not run by me: the whole suites, the mutation sites, the finders' harnesses and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
