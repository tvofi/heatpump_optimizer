Fix done: dd7d0225f3834f476b8d239ab1398586b1ef147a

# fix-r13-seam-lifecycle

Code: `refs/heads/handoff-wip/r13-seam-lifecycle` and its `-wip` twin, same commit. Two commits on the merge of main `15423b9ab7` and R13-REPLAY-HOME `08c11494b8`; `coordinator.py` with its seam map and ledger rows is the last one. BODY.md and TITLE.txt beside this file. Main has moved since to `a4616261f6`; it merges without a conflict and was not merged in.

## What ran, and where

- Every script the scoped gate selects, each in its own process and not through `tests/run.sh`. Most ran one to four commits before the head. Six were red on the first pass (`features`, `features_cycle`, `finite_boundary`, `manual_plan`, `config_flow_steps`, `structure`) and one on the last (`harness_headers`). Each cause was repaired and each script passed when run again.
- Of these, `features`, `features_surface`, `features_cycle`, `manual_plan`, `structure` and the card scripts ran on the final production code. `entities` and `stress` ran on it with main merged in, `harness_headers` on the head itself.
- `env_drift --all` ran before the last production line changed: a second reload keeps the mark of the first. That line touches no solve.
- `mutation_table.py --scope changed --max 0`: empty pool. The 50 sites were driven with `--scripts` naming `features_surface` and `features` alone; the full driver list had driven only a few of them after an hour.
- Closures of `features_surface`, `debug_collect` and `manual_plan` recorded again at the head: no change.
- mypy census under the pinned interpreter: no error. It ran before the last line named above.
- `prepr.sh`, scoped, code and closure steps skipped as ordered: rc 0. The red history of the branch was not read in this box.
- Finders' harnesses, the reviewers' probes and the null control over 32 houses: at the head.

## The relay's points

1. An old plan says it is old: the plan sensor gives both keys beside a plan. The card's words: R13-CARD-HOUSE.
2. Fuse advice outlives its fuse: fixed.
3. L3, the last save behind a slow replay: fixed. Unload 2.5 s with a replay of 6 s, totals and heartbeat saved.
4. Suspicions. Fault record closed by entry: fixed. A meter change between the release and the last booking: fixed. Duty switch: refused, a failed save stays marked and is tried on the next pass. Accuracy store: refused, nothing awaits between the record and its save (`coordinator.py`, the cycle's tail). Legionella hold: refused, its code states that a stop starts the hold over.
5. Carries with no build: each is named in the body with its place.
6. `publish` and `publish_config` have their method form again. `self._comfort_weight()` is still read by one caller; the branch that removes it must change that line.
7. R13-REPLAY-HOME is merged, not copied. Its second reader's two faults (the booked check that compares nothing, the lost range and step) are in this copy too, for its own branch to repair; merge it again when it moves.

## The roster's night points

Plan hub beside the pipeline: built, `seam_cut_total` 304 by the counter in this tree; the corrected counter of R13-MEASURES-HONEST was not run here. Undo without a migration step: R13-COMFORT-MONEY. Rooms design: R13-NZONE-ACTUATION. The others are points 1 to 3 and 5 above.

## For the lead

- Architecture score: dS +0.0011, and the tool says WORSENS because `coord_footprint` rises 2069 to 2097. The body gives the reason, which its gate accepts. No structure budget is raised.
- The outdoor-forecast figures (24 and 20 cells) are the first seat's reading and were not run again.
