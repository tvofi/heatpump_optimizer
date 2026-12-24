Design review: approve 83ab55c2c9cffb36f5ff2b6ac275beafe09a1c76 (parts P1, P2, P3, P5)
Design review: revise 83ab55c2c9cffb36f5ff2b6ac275beafe09a1c76 class-open (part P4)

Group R12-MOVE-M2-SOLVE-PIPELINE, read as the difference from e4e25b86b43a with the prototype patches applied at fb6a588c058e. P1's approval and its four conditions stand as in this branch's previous commit (be3e7c325b86). P4 cannot start before part 1 of cycle-lifecycle, so its correction delays nothing.

Rulings applied (orchestrator): P4 also fixes the "off" that is lost when a quarter begins during the supply switch's own call; the plan's sentence on the write buffer is corrected to P3's scope; the score shortfall against the plan is a deviation for the architect and no revise point.

## P2: approved

The probe reads here as in the note: lowest ceiling 0.0, 3.06 and none. The builder can start now. When P3 later moves the ceiling into solve_record, the two pins move with it. Carry: dismissed: a condition on P3 below (item 7)

## P5: approved

The three points are answered: the six fixtures and three keys are named and claimed, the failing test counts over the horizon and the two plans, and the plan file keeps its shape because plan_view puts the rows back.

## P3: approved

Read against `async_run_optimization` at the base: the order of gate, horizon, record, solve, the three ways out, commit, cut and tail is the same. The life probe prints the same nine result rows on both trees; only the logged tracebacks differ.

Conditions for the builder:

- Structure and architecture score at the base and on the part come first; a budget that would rise comes back to the designer. Carry: dismissed: a condition on P3 itself (item 8)
- `tools/audit/enumerate.py`, `tests/features_inputs.py`, `tests/features_surface.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/worker_deadlines.py`, `tests/manual_plan.py`, `tests/optimality.py` and `tests/doc_claims.py` also name something P3 moves. Carry: dismissed: a condition on P3 itself (item 9)
- The base records the released pins before it takes the plan, P3 after. If that record raises, the base keeps the old plan and P3 has taken the new one with the old action. Keep the base's order. Carry: dismissed: a condition on P3 itself (item 10)
- The check that an assignment to a read-only name raises runs where `tests/solve_state.py` is not imported, since that file puts the setters back. Carry: dismissed: a condition on P3 itself (item 11)

## P4: revise, one rule

The rule is right and has the right owner. Read here with an own probe: calls that take time, the minute tick running beside them, the device slow for the whole hour. The unit is output-minutes: minutes 16 to 44 in which the two topics, the frequency or the valve stand on another step's value. The curve offset is left out, because it moves by at most 3 K a write.

| case | base | P4 |
|---|---|---|
| every call 50 / 90 / 180 s | 34 / 36 / 36 | 10 / 16 / 27 |
| the same, step 1 stops the pump | 32 / 64 / 63 | 10 / 16 / 48 |
| "off" sent at minute, same three | 33.4 / 40 / 51 | 21 / 26 / 48 |
| only the switch slow, 60 / 300 / 600 s: "off" at minute | 30 / 30 / 30 | 16 / 20 / 25 |
| two steps begin inside one write half, 32 cells: sum, worst | 1516, 64 | 1373, **86** |
| only the valve entity slow, 600 s | 65 | **92** |

A write under way when its step ends is let through and corrected in the second pass. That holds for one step boundary.

1. **"Two passes at most: a third step is the tick's" does not hold.** When a step begins during the second pass, the re-cut before the next writer stamps that step. The tick compares the stamp, finds the step served and passes over it, so the writers that ran earlier in that pass keep the old value until the next cycle. This is the loss the note's own second pass exists to prevent, and it makes 9 of the 32 two-boundary cells worse than the base (up to 86 against 64). Wanted: run_writers answers True, "still owes", when its last pass did not end in the step it was cut for. The tick then runs the tail again, where only changes are sent. Tried here as a change of a few lines: the sum falls from 1373 to 883 and no two-boundary cell is worse than the base; the slow valve reads 62 against 65. The one-boundary readings do not change. Its price: with one 600 s device the "off" of the next step can wait for the running tail (minute 45 to 55 instead of 35). Wanted as well: a failing test with a boundary in the first pass and one in the second.
2. **Release.** On this base a release during a call at the boundary is followed by the whole second pass: up to four more sends after the release (both topics, offset, valve). In the cycle-lifecycle snapshot `may_write` and the in-flight block refuse them, so P4 must not stand on less. Wanted: the loop also ends when `entry_released` is set, and a pinned check with the release in each call at the boundary: no send beyond the base's.

Ruled on, no change wanted: the repeated topics when a second pass runs (same broker, same value, only at a boundary); the pump mode and the set-points, which have their own one-minute pass and are at most a minute late.

Notes for the builder:

- The docstring "each one's own record drops the repeats" is not true of the two topics in a cycle. Carry: dismissed: wording inside P4 (item 12)
- The writers' answers are now all counted as owed, where the base counted two of five. The other three answer nothing today; a check pins that. Carry: dismissed: a check inside P4 (item 13)

Not run: the converted tests, structure.py, the architecture score, P4 on top of cycle-lifecycle.
