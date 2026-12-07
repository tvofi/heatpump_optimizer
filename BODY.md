Owner order (tvofi, 2026-12-07): on a phone the plan page's swimlanes are too small to read, and the schedule draws group work running through the token pauses. This change makes the lanes keep a readable size and scroll sideways, and it stops the scheduler from placing any group work inside a pause.

This branch is cut from #4172's head (`e97887ba`), so its diff over main includes #4172. The delta over #4172 is two commits. The first touches `tools/plan/replan.py`, `tools/audit/seat/plan_page.py` and the `plan_page.py` instrument page. The second repairs two defects #4172 carried, which turned its CI red:

- `tools/plan/group_costs.py` named round 11's roster branch as its `--roster-ref` default. It now asks `roster_lib.reader_ref` and `show_roster`, as `replan.py` does.
- `replan.py`'s `_ISO_IN_TEXT` was a second copy of `gh_calls.STAMP`. It now imports it.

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

173ac014d803c6acd4c224283c8b63d99c29ea3d, the code head of `handoff/r11-plan-page-mobile-pauses`, measured on origin/main 7a0615c593 at 2026-12-07T08:10Z. `git merge-tree` with origin/main reports no conflict. The close-date figures above were taken at c33f0b2b, the first commit. A plan-beat run at this head gives Mon 14 Dec 15:44 UTC with pauses (Sat 12 Dec 08:59 without), 84 bar pieces and none overlapping a pause; the later run start is the only reason the date moved.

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

These are #4172's reds at `e97887ba`, which this head carries:

- `governance / wave-script`: the agreement lane reported `UNREGISTERED "\\d{4}-\\d\\d-\\d\\dT\\d\\d:\\d\\d:\\d\\dZ" in tools/audit/seat/gh_calls.py, tools/plan/replan.py`. It came from #4172's `replan.py`. Fixed: `replan.py` now imports `gh_calls.STAMP`, and `agreement_py.py --run` here gives `RESULT divergent=0 unregistered=0 dead=0 refused=0`.
- `governance / instrument-self-tests`: four separate causes.
  - Fixed: `roster_lib.py --self-test` refused `group_costs.py:566: argparse default: audit-r11 / wave-r11`. It now passes: 135 checks, 0 failed.
  - Not fixable here: `selftest_scope static` reports `STALE tools/ci/selftest_closures.json ... ['self-tests-outside-seat']`, because #4172 added `group_costs.py --self-test` to that governance.yml step. `selftest_scope.py record` needs strace and runs on Linux only. The `selftest-absorb` workflow re-records it from main's push run after the merge; a Linux seat can record it before.
  - Main's own red: `owner_only_channel.py` (`RESULT arms=48 failed=1`) and the `check_scopes.py` self-test fail the same way in main's 2026-12-07T07:10Z governance run 47769736977 at 9cd3b1e48e. Neither file is in this diff.
  - Not caused by this diff: `ci_predict.py --self-test` reports 5 failed (the agreement-lane prediction arms). The same 5 fail locally on a clean origin/main 3deb75ef checkout, and main's CI passed them. Their fixtures report `raise-justification` divergence in `budget_raise_gate.py`/`policy_lint.mjs`, which this diff does not touch.
- `tests / fast (3.14, 1/3)`: `tests/entities.py` reported `1 of 2898 ENTITY CHECKS FAILED`. The failing check is its `roster_lib.py --self-test passes` arm, which runs the same check as above, and the same fix applies (it now passes locally).
- `tests / nightly-status`: not caused by this diff. It grades main's last concluded nightly: the `slow` job of scheduled run 47590023953 at 3f27f27 failed.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
