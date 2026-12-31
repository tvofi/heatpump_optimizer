Two parts of the CI-time group R13-OWNER-CI-TIME, parts 1c and 5.

**The median run does not get shorter.** A replay of 30 recent first-attempt pull request runs of `ci.yml` over the workflow's own `needs` took 0 % off the median of 98 minutes, for either part or both (the review's replay, on the head before this repair). What the change is for:

- Part 5: a mutant's run ends at the first failure the driver's own `R` counts. That helps the runs that carry new mutants and lowers the load on a seat's machine. The baseline run is never stopped.
- Part 1c: `graders-head-copy` no longer waits for `coverage`. Only the new `coverage-grader-head-copy` job does, and it runs only when the grader changed. This removes a wait from some runs.

`.github/workflows/tests.yml` is code-owned, so this needs @tvofi's review.

A stopped run can differ from a whole run in a driver that takes a counted failure back, or that expects `__file__` to be absolute. The review found neither in the admitted drivers.

## Head

`546a9c46776cf34aba309ae03cecff7aeef4d5cb`

## Mutation proof

Each line of the stop rule and of part 1c was broken in a copy and the new checks run alone, cut out of `tests/entities.py`. Every mutant was red:

- `a mutant run stops at the first failure its own R counts, and only there`: with the own-`R` test dropped, the main-process test dropped, the descendant kill dropped, the own kill dropped, every driver admitted, `stopped` not counted as a kill, the marker return dropped, and the stop turned off in `run_script`.
- `graders-head-copy waits for no lane, and the head's coverage_ratchet.py still runs, after coverage, when it changed`, or the job canon: with the arm waiting again, the new job always skipped, the output dropped, and the run made harmless.
- `main() drives the null control and the mutant with stop, the baseline without`: with either `stop=True` in `main()` deleted.

With the review's signal harness, an interrupt or termination sent to the run's process group left no driver alive, whole or stopped.

## Null control

The unmodified head passes the same cut-out checks, and `tests/entities.py` passes whole.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
