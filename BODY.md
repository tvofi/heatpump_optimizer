Two records changes for the next records pull request: the self-test reads #4898 carries, regenerated at main's tip, and the round 12 owner rulings.

1. `tools/ci/selftest_closures.json`: 872 reads added to 35 steps, none dropped, over main at 659aa761a9d8. Source: main push run 51838421852, job `governance / instrument-self-tests` (finished, success; the run's overall conclusion is cancelled), whose drift step printed `ABSORB OWED: 872 read(s), 35 step(s)`. The run's artifact could not be downloaded in the box that built this (its storage host is refused), so the source table was rebuilt from the printed `+ step` lines of the job log and absorbed by `tools/ci/selftest_scope.py absorb`. The result holds the 5 reads of #4898's head, whose runs are 51372642597, 51271576822 and 51217836759.
2. `dev/programme/RULINGS.md`: the section from c171dcfedf, and the rulings given on 2026-12-25 after it. main had no newer lines in that file.

## Head

`d13623459d241c4b38e5ff2e9f78a6dc02f02758`

## Mutation proof

n/a: generated data and a record of rulings; there is no code here to mutate.

## Null control

n/a: no behaviour claim; the table's control is `selftest_scope.py grows` against main's table, which reports no dropped read.

## Figures

- the table's review, which this box could not complete and a reviewer with artifact access can: `python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head e4315bc1d8dd144674169b20c454606a1e3ab648` (the table-only commit). Here it answered VERIFY-REFUSED because the artifact was unreadable.
- reads dropped from main's table: `python3 -I tools/ci/selftest_scope.py grows --old <main's table> --new tools/ci/selftest_closures.json`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
