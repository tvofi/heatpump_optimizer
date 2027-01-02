Fix done: 9bcb92555c79da45c4dc2bd1aafa8123d3fd63ca

Code on `handoff-wip/r13-seam-speed`, on the predecessor's 4f22da566f. `BODY.md` and `TITLE.txt` are ready; the body check passes.

**Result:** plans of houses behind a mixing valve come 1.8 to 4.2 times sooner and stay the same to the bit. 35 of the 56 kinds listed still take over 60 s on a Pi 4, each with what takes the time and what is next (`tests/work_budgets.json`).

## The two notes of the design's review
1. **One BLAS thread over the continuation: built.** The pin sets no thread variable and goes red without it.
2. **A speed for shortened solves of its own: built**, with the 900 s case as its test. An older store counts as one kill at most.

## Needs the owner's approving review
- **Raises, allowed on 2 January under mandate 8291310856:** 36 rows of `traced_peak_mb` (51 before a payment) and `summer/1z/space/valve` from 1.54 to 4.05. Reasons are in the commit messages and the body.
- **`tools/policy/budget_raise_gate.py`** learns the fields of the new `tests/work_budgets.json`. The gate of the base does not know them and will count every figure in it as a raise.
- The body's last architecture line, dS +17.8556, holds the predecessor's gain. This branch alone reads 0. Write it anew once the predecessor has merged.

The four points of the group's new carry are answered in the body, under "The group's carries".

## Checks
- Green at this head: stress (140 checks). Green one or two commits earlier, with only `tests/stress.py` changed since: features, features_plan, features_model, features_surface, guard_pins, entities, doc_claims, golden, env_drift (no drift), finite_boundary, harness_headers, class_ratchet, debug_collect, cycle_lane.
- Mutation table: nothing unpinned. Typing, structure, no-copies, closures and prepr (scoped): passed.
- `coordinator.py` is not touched. Not finished: `tests/arch_score.py` ran past 50 minutes here and is left to CI. A real Pi 4 and a real quick solve were not measured.

## Not met
- #5432: fewer calls than at the audit's baseline (4,366,394 against 4,428,304), not back to December's.
- The one limit of 60 s is held by exact counts of a gradient, not by seconds: another kind of processor ends on up to 29 % more gradients.

Full-day rows for R13-STRESS-GUARD are named in STATE.md. This session ran one Opus helper, while the rule was lifted, as an attack on the diff; three of its four findings are repaired, the fourth is in the body.
