R12-OWNER-RELEASE-SPEED: `tools/replay/release_speed.py OLD NEW` measures, on one machine, solve CPU time and the solver's scipy evaluations of two refs on the replayed houses. Each ref replays the fixtures with its own `tests/replay.py` (no second replay path). A round runs old, new and old again (the null), one process at a time, in an order that rotates; the reference solve (`stress.reference_solve`) is sampled around every solve. Red only beyond the null: time over reference above the widest old/old reading, or evaluations above what the null moved. `--plant-check` replays HEAD with and without a planted 1.5x slowdown; `--self-test` checks the verdict on given rows in the standard library, and `instrument-self-tests` runs it (the step installs no replay dependencies, so the replayed check is run by hand).

Decision: a release's solve speed against the previous one is measurable by one command; expect about 75 minutes for install-away (one replay is about 8 to 9 minutes on this box).

## Head

5fe39e239614a84f4248ac653fdefc019b2e3510

## Mutation proof

`judge` returning False: `release_speed: a planted 1.5x slowdown is red` and `release_speed: more evaluations than the null moved are red` fail. Threshold `time_null` replaced by 1.0: `release_speed: a slowdown inside the null is green` fails (`tools/replay/release_speed.py --self-test`, also run by `tests/features_dhw.py`; the mutants were measured before the checks moved into `self_test`, with the same rows).

## Null control

`--plant-check` (synthetic-dhw-only, 3 rounds): planted 1.5x read new/old 1.512 against a null of 1.030, RED; HEAD against HEAD read 0.998 against a null of 1.015, green.

Known case, v11.1.0 against v11.2.0 on install-away (3 rounds; run at the first commit, before the self-test wiring, with the same measuring code): old median 515552 ms solve CPU [499277..515746], new 539370 [527435..572151], null 518134 [505863..550677]; reference medians 28.34 / 28.76 / 29.03 ms. Evaluations old 67704 (32 solves), new 71386 (31 solves), null 67704. Time over reference new/old 1.048 against a null up to 1.043; evaluations 1.0544 against 1.0000: RED. The evaluation count carries the signal; the time signal alone clears its null by little on this machine.

## Figures

- `python3 tools/replay/release_speed.py --plant-check` -> the planted and null readings above.
- `python3 -I tools/replay/release_speed.py --self-test` -> 3 passed, 0 failed.
- `python3 tools/replay/release_speed.py v11.1.0 v11.2.0 --fixture tests/replay/install-away.json` -> the known-case readings above.

## Red checks

none. The `.github/workflows/governance.yml` step is a code-owned path, so it needs the owner's approving review.

## Architecture score

n/a: no budget moves.

## Forward-carry

The verdict counts any evaluation increase above the null as red, and the null on evaluations is exactly 1.0 for a deterministic solver, so a release that moves evaluations by one is red. Carry: R12-OWNER-RELEASE-SPEED

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
