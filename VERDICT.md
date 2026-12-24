Fix review: merge e5f718e3c0f487e395a31d08f01776f5b3a6401c

bus-nonce: e86343d846aef7ad696a816c340caefd

pending-ci: gate

Carried from b35b61aec71acb61f4c19dd84c965e8ba17d1db9, which another reviewer gave merge. That review stands for the change itself; I read only the two commits on top. Nothing blocks on code, tests or harness.

## The delta: two commits

1. fc4c37d2e2 merges main at 744e9a7735. `git show --remerge-diff` is empty, so nothing was resolved by hand.
2. e5f718e3c0 adds `dev/programme/delivery/4911.md`, one line that names this pull request and its group.

The branch's own patch is unchanged: `git patch-id --verbatim` is the same before and after for each of its other files but one. That one is `dev/audit/config/scopes.json`: main now holds the same move of `tools/release/**` from s2 to s10, so the branch no longer changes the file.

## Main against this change

- Four of the branch's remaining files were also changed by main: `store.py`, `tests/features.py`, `tests/features_surface.py` and `tests/finite_boundary.py`. In `store.py` main adds rows for `sysid` and one snapshot store; this branch replaces two rows of the driving grade's day book. No row is shared.
- The removed day-book keys `kwh_lo` and `sek_lo` have no reader left in the code, and main brings none. The one test that names them feeds an old stored book on purpose.
- Main's change to `wood_fuel.py` only shares a repeated record; `wood_fuel_ready` and `simulate_wood_slots`, which this group's tests drive, are as they were.
- The merge adds no field to a class whose fields a test walks.

## Checks

- `tools/audit/check_scopes.py --repo . --ref HEAD` at this head: rc 0; D5 s2 4388 and s10 4019 of 4500.
- GitHub at this head, read before publishing: `tests / nightly-status` is red, which reports main's own night. One `gate` run is red because it ended while the main run was still going ("still being judged; their gate decides"). The suites, coverage, closures and mutation had not ended.
- Not run by me: the suites, the closures, the mutants, the stress sweep and the whole gate.
