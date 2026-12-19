The selftest-absorb job (`.github/workflows/selftest-absorb.yml`): main's push runs measured self-test reads `tools/ci/selftest_closures.json` misses, and this pull request commits them -- 32 read(s) added to 7 step(s), absorbed from run(s) 50478297662,50469974156,50448077768,50425905926,50365562235,50304370343,50249311097,50232466610 by the parent's own `selftest_scope.py absorb`. The diff is that table alone, which is outside code ownership (`.github/CODEOWNERS`, owner ruling 2026-11-29 D1); the job merges it once `selftest_absorb.py`'s automerge guard and `verify` pass at the head (D2).

## Head

`9cd6be16867c65d8d1b11044d71e19a4a124ce5d` (the standing ref's commit on main's tip; its message names the `--at` and `--run` ids the review regenerates)

## Mutation proof

n/a: generated data only -- the one file is `tools/ci/selftest_closures.json`, written by `selftest_scope.py absorb`; there is no code here to mutate.

## Null control

n/a: no quantified claim beyond the review below, whose control is the regeneration it runs.

## Figures

- the review, re-run at the head: `python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head 9cd6be16867c65d8d1b11044d71e19a4a124ce5d` -- the head changes the table alone, a regeneration at its parent over its runs is byte-identical, and `selftest_scope.py grows` finds no read of the parent's table dropped.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

