Fix done: fb3ac70633e6c9eb4947e2b0ebe1487bb73dfb92

Code: refs/heads/handoff-wip/r13-day-record. Base: refs/heads/handoff-wip/r13-repairs-joined at c30f79a4c5, which holds main 33fe6194ce. `coordinator.py` is alone in the last commit. BODY.md and TITLE.txt lie beside this file.

## Left for whoever opens the pull request
- The licence box in BODY.md is not ticked; prepr refuses only that. It is a certification, so I did not make it.
- `custom_components/` and README changes need the usual reviews. No budget is raised.

## Checks
| check | head | result |
|---|---|---|
| scoped gate (`GATE_SCOPE=auto`, goldens against the merge base) | 3caad25f11 | 42 commands green, `tests/entities.py` red on one check: the sun's source was read straight from the options |
| `tests/entities.py` | fb3ac70633 | 3533 of 3533 |
| `tests/features_surface.py`, `tests/env_drift.py --all`, `tests/finite_boundary.py`, `tests/debug_collect.py`, `tests/features_cycle.py`, `tests/structure.py` | fb3ac70633 | green |
| pins: `mutation_table.py --pin-killed`, then `--max 0` | fb3ac70633 | 63 of 63 pinned, pool empty; my own run, not the servers' |
| closures | fb3ac70633 | 34 scripts re-recorded; `ci_predict.py` predicts no red |
| archscore | fb3ac70633 | dS -0.0132, `coord_footprint` 2070 to 2089, explained in the body |
| prepr, scoped (code and closure steps skipped as ordered) | fb3ac70633 | only the licence box |

fb3ac70633 differs from the gate's head by one expression in `coordinator.py`, the save-cadence check in `tests/features_surface.py` and the pins. The other gate scripts were not run again on it.

## Review points
- Live review 1 to 3 and the second reader's 1: fixed, each with a check that failed first. `harness/p1_pending_at_head.txt`: no run time missing in 12 of 12 cases. `harness/reviewer_mutants.txt`: the reviewer's 69 one-line changes at 3caad25f11's record code; besides the unchanged control, three show UNSEEN or NOT APPLIED, and the body says why.
- The design review's notes 1 and 2: done. The longest action survives a restart, and the solar, tariff and room-list houses have readings and a surplus.
- The roster's five points of 2 January: three fixed, two carried (R13-LOOK-BACK, R13-SEAM-LEARN-EVIDENCE).

## Departures from the approved design, to be confirmed
1. A file leaves out rows older than two weeks. A restart while the clock is more than two weeks ahead therefore costs the old rows.
2. A stop keeps the runs and reasons of the unsettled quarters, with no energy.
3. The room is the sensor's own reading, or the listed rooms' mean when all of them read.
4. A sun column, asked for by the lead. Empty without a source.
5. `running_signal.py` is one file more.

For R13-LOOK-BACK: `note_settled` takes `listed_c` before `sun`, so its prototype's call has to name `sun`.

## Notes
- One mutant of `quarters` in `day_record.py` turns its loop endless and takes 10 GB before it dies. It is pinned, so no job drives it again unless the line changes.
- Ten kinds of house, 30 runs: totals identical at base and head. `harness/design_measure_at_head.txt` has no readings for its solar, tariff and room-list houses; the checks in `tests/features_surface.py` do.
