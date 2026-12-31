Fix done: d82171779cbfe3edd5e870d68826eca1437d51dd

# build-r13-ci-time-1

Branch `handoff-wip/r13-ci-time-1`, base `3e0d92eee2`, two commits: `ea66e1a989` (part 5), `d82171779c` (part 1c). No pull request. No budget raise; `tests/structure.py` passes. `design.md` is design `22f390a43c` with review notes 1 to 9 put in (note 10 was not asked for).

## Part 5: a mutant's run ends at its first new failure

- **Where it applies.** Mutant runs and the null control, for a driver whose every exit outside a function is `sys.exit(R.close(...))` (13 drivers). It ends when the module's own `R` counts a failure, in the main process. A marker file says so, not a printed line. Every other driver, every baseline and every run not stopped is judged as before.
- **A stopped run** reads `rc=1 failed=1`, so a new pin's reason text does not depend on what would have failed later.

| proof | result | where |
|---|---|---|
| the 38 pins, through `run_script(stop=True)` | 37 killed; `draw_range.py:330` lives (the stale pin) | `logs/pins.log` |
| a planted FAIL line, and another counter going red | not stopped, not killed | check in `tests/entities.py` |
| a driver that only refuses (exit 2) | not stopped, not killed | same check |
| a real red with a child holding the pipes | stopped, killed, returns at once | same check |
| clean run of the 13 stoppable drivers | none stopped, none killed | `logs/clean.log`, `entities.py` below |

- `entities.py` in `logs/clean.log` reads stopped: that copy held a wrong expectation of my own new check. At the final commit's part 5 and 1c it ran clean through the wrapper: rc 0, not stopped, `ALL 3500 ENTITY CHECKS PASSED`, 1384 s (`harness/ent.py`).
- The other 28 drivers are not wrapped, so their clean run is unchanged; I did not run them.

## Minutes of the job on one real head

Head `d8ffd46d0e` (before its pins), base `9b4f4fb45d`, `--pin-killed --jobs 3`, 4 processors, not GitHub. `harness/job.sh`.

| run | before | after | verdicts |
|---|---|---|---|
| one driver (`--scripts tests/features_actuation.py`), 9 mutants | 770 s (12.8 min) | 741 s (12.4 min) | identical: 7 pinned, the same 2 live |
| all drivers, `--budget-minutes 120` | 1607 s, 1 pinned, 8 cut by the budget | 1935 s, 2 pinned, 7 cut | not comparable: different work |

- **The measured saving on this head is small (4 %)**, well under the design's modelled 29 % for the job. One head, one run per arm, machine shared with nothing else during these two runs.
- A head whose remaining mutants all survive gains nothing: on `8b71c99fff` (after its pins) the drive step ran 4792 s with no mutant killed. Its "after" arm I stopped.
- In the pin run, the five killed `features.py` pins averaged about 370 s against 1477 s for the whole script; the five `entities.py` pins about 100 s against about 1384 s (other machine load differed).

## Part 1c: `graders-head-copy` does not wait

- The head's `coverage_ratchet.py` needs the JSON `coverage` measures. It moved to a new job, `coverage-grader-head-copy`, which runs after `coverage` and only when the pull request changes the grader. The design did not name a second job; that is my choice.
- `_PT_JOB_CANON` follows, a new check pins the new job, and one message each in `tests.yml` and `tools/pr/prepr.sh` names it.
- Broken grader, run locally with the workflow's own steps: detection gives `coverage_ratchet=true` (control: `false`), the head-copy step exits 7. Not run on GitHub.

## Checks

- `tests/entities.py` whole: 3500 of 3500 pass at the final tree.
- Not run: the rest of the gate, `prepr.sh`, card tests, anything on GitHub. No claim or golden file touched.
- `tests/entities.py`'s fake `_mut_an_run` takes `**_kw` now.

## For the reviewer

- A stopped-capable run starts in its own process session, so that the stop can kill the driver's children with it. A signal sent to the job's process group therefore no longer reaches such a driver. I killed an earlier timing run of my own that way; drivers it had started may have run on for a while, during the all-drivers `--pin-killed` "before" arm. A cancelled CI job ends the runner, so I judged this acceptable.
