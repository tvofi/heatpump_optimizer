Owner order (tvofi, 2026-12-07): on a phone the plan page's swimlanes are too small to read, and the schedule draws group work running through the token pauses. This change makes the lanes keep a readable size and scroll sideways, and it stops the scheduler from placing any group work inside a pause.

This branch is cut from #4172's head (`e97887ba`), so its diff over main includes #4172. The delta over #4172 is one commit, which touches `tools/plan/replan.py`, `tools/audit/seat/plan_page.py` and the `plan_page.py` instrument page.

- `tools/plan/replan.py`, in `apply_capacity` (the scheduler's move from seat time to wall time):
  - Each group gains `segments`, its wall-time work intervals with every pause it crosses cut out (`wall_segments`).
  - A start that falls exactly at a pause's start moves to the pause's end (`wall_start_minutes`). Before this change it stayed at the pause's start, so a bar could begin inside a pause.
  - A group that crosses a pause keeps its start and ends exactly that pause's length later. Finishes and the closure were already moved past pauses, so this change does not move the close date (figures below).
- `tools/audit/seat/plan_page.py`:
  - A bar is drawn as one rect per segment, leaving a gap where a pause interrupts the work. The slot-occupancy line counts only segments.
  - The swimlanes SVG has a minimum width of `max(1180, the width giving LANE_MIN_PX_PER_HOUR = 6 px per hour)`, set through the `svg.lanes{max-width:none}` CSS rule. A 375 px screen therefore scrolls the timeline instead of shrinking it, and no lane is drawn under 24 px.

Live run with plan-beat (`beat_round.py plan-beat`) from `$S/r11/proto/PLAN-CAPACITY/wt`:
- Before, at `e97887ba`: closure Mon 14 Dec 14:00 UTC with pauses (Sat 12 Dec 07:15 without). 36 of the 50 swimlane bar rects overlap a pause band.
- After, at this head, about 4 minutes later: closure Mon 14 Dec 14:04 UTC with pauses (Sat 12 Dec 07:19 without). That is the same closure, moved by the run's later start. There are 86 bar rects (the work segments) and none overlaps a pause band.
- On a 375x812 viewport the lanes are 24 px or taller and the timeline scrolls sideways. Before, the whole 1180-unit chart was squeezed into about 330 px.

## Head

c33f0b2b7ac03ddd64a2a6449e56dfd14c03f467, the code head of `handoff/r11-plan-page-mobile-pauses`, measured on origin/main 3deb75ef54 at 2026-12-07T06:34Z. `git merge-tree` with origin/main reports no conflict.

## Mutation proof

- The new `replan.py` self-test check (`capacity: no group's span intersects a pause; a group crossing one is split there, keeps its start and ends exactly the pause's length later`) was written first. Against #4172's scheduler it went red, together with the extended null control, before any code changed: `self-test: 3 failed`, and the third failure was the unmutated copy's own null control.
- `replan.py --self-test`, mutation `capacity-split` (`t = max(t, y)` replaced by `pass` in `wall_segments`): rc=1, killed.
- `replan.py --self-test`, mutation `capacity-start-past-pause` (`if left < room:` replaced by `if left <= room:` in `wall_start_minutes`): rc=1, killed. Both new mutants are in the self-test's own mutation table.
- `plan_page.py --self-test` mutants, each from a copy of the file:
  - Bars drawn from start to finish, ignoring segments: `swimlanes: a group's bar is one rect per plan segment ...` goes red.
  - `max` replaced by `min` in the minimum width: `swimlanes: drawn at least their own width and LANE_MIN_PX_PER_HOUR px per hour ...` goes red.
  - The `svg.lanes` CSS rule dropped: the same check goes red.

## Null control

- `capacity null control: no pause, the same plan (order, instants, critical path)` now also requires every group's `segments` to equal `[[start, finish]]`: with no pause, the schedule is unchanged.
- `capacity: a schedule spanning a pause shifts by exactly the pause length` still passes unchanged.
- On the page, a plan without `segments` draws one rect per group: the `swimlanes: a group's bar is one rect per plan segment` check asserts this.
- Self-tests at this head:
  - `replan.py --self-test`: 0 failed.
  - `plan_page.py --self-test`: 162 checks, 0 failed.
  - `state_docs.py --self-test`: all checks passed.
  - `tests/structure.py`: STRUCTURE RATCHET PASSED.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
