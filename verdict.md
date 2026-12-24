Fix review: merge 458342e47fa164190c27d58ad031ec7cfacb61f9

bus-nonce: b0ea9d76986ad41e911f389a4097345b
pending-ci: gate

Delta review of 4e2da14c11c1..458342e47fa1. The merge verdict at 4e2da14c (`probe/pre-4867-4e2da14c`) was given by another review seat. This reviewer read it and carries it; this reviewer's own last verdict was the block at 839de51d, which that seat's rounds found resolved.

## The delta is main, and nothing else (`ev/delta.txt`)

- It adds two merge commits. The first has the tree of 4e2da14c. The second merges main 0bd38e01 and is exactly git's automatic merge, without a conflict.
- **The pull request's own patch is unchanged**: the same patch-id before and after.
- The landing order the last verdict asked for is met: #4853 is on main.

## The cloud run `ciproxy/4867-4e2da14c` reads FAIL; none of its three reds is this pull request's

- **`mutation_table.py`, rc 1: main's, and gone.** The one site counted as added was `sensor.py:1411` from wave 1, which #4851 has since pinned on main. At this head: 558 unpinned sites, main has 558, none added.
- **`tests/golden.py`: the run's mode.** Strict mode compares with fixtures from another machine that are older than main. Nine scenarios run here in that mode, the six coordinator captures among them, all differ on plain main as well as on this head. The two reports differ in one line, in this pull request's favour: its re-recorded setup drawing now matches. The other scenarios were not compared; the last verdict's `env_drift.py --all` over all 57 found only this change's two claimed fixtures.
- **`tests/stress.py`: not reachable from this change.** One check of 133, the whole-sweep ratio, 69.33x against 68.54x. The product change is the setup drawing (`process_plant.py`), one new lookup in `pump_mode.py` that only the drawing calls, and the card. No solver or thermal code is touched. The same ratio read 70.89x to 72.77x on wave 1's own runs (`probe/rev-4853-4fdb7b28`). This is by reading; stress was not run here.
- The other FAIL lines in that log are planted cases from the script's own self-tests, as on other runs.

## Not run

- The gate, `tests/entities.py`, `tests/stress.py`, `tests/harness_headers.py` and the card tests at this head. The last verdict's card and mutation evidence carries, since the patch is the same. No cloud run exists on this tree. pending-ci: gate

## Findings

- Note: stress-ratio: the whole-sweep ratio is over its budget on main's wave 1 code. Carry: dismissed: the speed follow-up is ordered in R12-SEAM-solver-dhw-legs
