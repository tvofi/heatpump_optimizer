Owner orders (tvofi, 2026-12-06 ~23:50Z to 2026-12-07 ~00:05Z): the plan page should show any gaps that the weekly token limits cause, and account for them. Where feasible, the replan should order groups to make the best use of the two limits and their resets. It should recalibrate to recent spend per group type and size. The page layout should put the swimlanes first and give the tables a more polished finish.

- `tools/plan/replan.py --capacity FILE` (or `$HPO_CAPACITY`) reads run and pause windows by account.
  - The schedule is drawn in seat time. A pause cuts every running seat, and each cut costs `straddle_resume_minutes` (default 60, not measured).
  - A group not yet started that a pause would cut waits for the next window when that wait costs no more than the cut. Its slot goes to the next group in priority order, so short work fills the window's tail.
  - Every instant is then moved past the pauses before it. The slack is restated in wall hours, and the plan records the closure without pauses.
- `--group-costs FILE` (or `$HPO_GROUP_COSTS`) adds a per-run-window allocation: estimated p50 and p90 cost, overhead, budget and what is left, in % of account A's week. The file is written by the new `tools/plan/group_costs.py`; replan reads the JSON and never imports it.
- `group_costs.py` recalibrates each run:
  - an EWMA with a 24 h half-life;
  - a floor of 4 samples;
  - a rescale to the measured change in account %;
  - a ±30% clamp per run.
- `.github/workflows/governance.yml`: one line runs `group_costs.py --self-test` in `instrument-self-tests` beside `replan.py --self-test` (CI predict named it UNWIRED).
- `tools/audit/seat/plan_page.py`:
  - Layout: a compact header first (the closure with and without pauses, and the critical path with its slack), then the capacity strip, then the swimlanes with each pause shaded and labelled with its reason. The counts, phases, issues chart, flow and all tables come after.
  - Capacity allocation: a section listing the groups each pause cuts, the groups that wait for the next window, the per-window table, and the per-class prior, recent and blended cost with sample counts and the scale.
  - Self-contained: system fonts only, with no external font link.
  - Tables: sticky headers, zebra and hover rows, numbers right-aligned in tabular figures.

Measured on the r11 roster (`origin/handoff/audit-r11-roster`, `--start 2026-12-07T00:40:00 --slots 20 --seats 20 --coordinator-cap 3`): closure 2026-12-14T07:05Z with pauses against 2026-12-12T00:20Z without; 52.75 h of pause before close; 36 groups cut by a pause (mostly working fixers, which cannot wait); 0 deferred.

## Head

5a028df38407dc59c297f3197a62241e2925ae8d, the code head of `handoff/r11-plan-capacity-pauses`, measured on origin/main 0dca3ae40a at 2026-12-07T00:20Z.

## Mutation proof

- `replan.py --self-test`, mutation `capacity-warp` (`left -= room` to `pass` in `wall_minutes`): two checks go red. One is `capacity: seat minutes before a pause are wall minutes; ...`, which got [0, 30, 60, 241, 280]. The other is `capacity: a schedule spanning a pause shifts by exactly the pause length ...`.
- `replan.py --self-test`, mutation `capacity-defer` (`if waits_for_window(n, now) is not None:` to `if False:` in `build_plan`): `capacity-aware order: naive ordering misses a closure deadline the aware order meets` goes red (naive and aware both close at 2026-01-06T06:30Z). Both mutants are in the self-test's own mutation table.
- `plan_page.py --self-test` with the pause-band loop emptied: `capacity: a pause is a shaded band across the lanes, labelled with its reason; ...` goes red (160 checks, 1 failed).
- `group_costs.py --self-test`: the cost seat mutated the clamp, the sample floor and the waste term, and each mutant was killed.

## Null control

- Without a capacity file, the plan is byte-identical to origin/main's. The test ran origin/main's and this branch's `replan.py` on the r11 roster with the same `--start`. `plan.json` was byte-identical (sha256 272e19b25c8e9e60…) and stdout was byte-identical.
- Self-test arms:
  - `capacity null control: no pause, the same plan (order, instants, critical path)` covers unlimited capacity, which gives today's order.
  - `capacity: a schedule spanning a pause shifts by exactly the pause length` shifts by exactly L, with no resume cost and no deferral.
  - `capacity null control: a plan without capacity draws no band, strip or allocation` covers the page.
  - In `group_costs.py`, zero new samples change nothing.
- Layout: `dev/audit/harnesses/r11_plan_page_inventory.py` compared origin/main's page with this branch's page for the same plan.json. The result was missing=1, the removed external Google Fonts link, which the owner ordered removed, and added=1 (class `hero`). The page against itself gives missing=0 added=0.
- Self-test results:
  - `replan.py --self-test` (REPLAN_MUTATION_CHILD=1): 0 failed.
  - `plan_page.py --self-test`: 160 checks, 0 failed.
  - `state_docs.py --self-test`: all checks passed.
  - `group_costs.py --self-test`: ok.
- Four `plan_page.py` self-test checks were reworded to the owner's new order: the swimlanes come before the phases and the issues chart, and the tab pane starts at the hero strip.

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
