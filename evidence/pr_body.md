The selftest-absorb job (`.github/workflows/selftest-absorb.yml`): main's push runs measured self-test reads `tools/ci/selftest_closures.json` misses, and this pull request commits them -- 10 read(s) added to 10 step(s), absorbed from run(s) 47161865067,47146667544,47102857464,47069141878,47068466897,47062148143,47061288361,47060430494,47059413186,47058260882,47056302487,47054962174 by the parent's own `selftest_scope.py absorb`. The diff is that table alone, which is outside code ownership (`.github/CODEOWNERS`, owner ruling 2026-11-29 D1); the job merges it once `selftest_absorb.py`'s automerge guard and `verify` pass at the head (D2).

## Head

`5ecce031f583c1951efac1fa2d584a2ae5c040ed` (the standing ref's commit on main's tip; its message names the `--at` and `--run` ids the review regenerates)

## Mutation proof

n/a: generated data only -- the one file is `tools/ci/selftest_closures.json`, written by `selftest_scope.py absorb`; there is no code here to mutate.

## Null control

n/a: no quantified claim beyond the review below, whose control is the regeneration it runs.

## Figures

- the review, re-run at the head: `python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head 5ecce031f583c1951efac1fa2d584a2ae5c040ed` -- the head changes the table alone, a regeneration at its parent over its runs is byte-identical, and `selftest_scope.py grows` finds no read of the parent's table dropped.

## Red checks

none

## Forward-carry

none

## Friction

none

