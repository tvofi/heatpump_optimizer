# `plan_page.py`

- `plan_page.py` — renders the round's plan page (HTML) from
  `tools/plan/replan.py`'s plan.json, the roster through `roster_lib`, and
  GitHub's issue and pull-request state (`gh`, or `--github-snapshot`):
  swimlanes on the plan's time axis with the slot-occupancy strip,
  critical-path marks and planned stamps; the group ledger with status
  classes, PRs, struck closed issues and blockers; waves, stamps and the
  ETA method, every figure plan.json's. After the swimlanes, capacity
  section, status counts and phases comes the issue chart: open issues on
  not-done groups projected to close at the last carrying group's finish
  (closed ones dropped, unplanned ones flat), omitted with a note when `gh`
  is absent. When: after a replan at a wave
  edge, through `state_docs.py --plan`, which publishes it as `PLAN.html`
  beside the plan table. A group whose stage is a human disposition is
  `held`, never merged or ready. Refusal: a plan `replan.stale_reason` calls
  stale (its roster blob is not the roster's at its ref now; an `origin/` ref
  is fetched first), `replan.check_plan` refuses, or the plan records no
  duration model -- exit 1 and the UNAVAILABLE page (what could not be read,
  every figure a dash, no table), never a page of zeros. `--check` of
  replan.py applies the same freshness rule. `--self-test` carries the
  scratch generator's five defects as fixtures, each killed by its mutant in
  `dev/audit/harnesses/r10_plan_page_mutants.py`. A discharged group
  (replan.py's per-group `discharged`: merged, `carries-open`, every carry
  marked) renders merged, labelled with the record step it still owes (close
  or re-own its open issues, then `set-stage done`), and clears the edges on
  it. After the issue chart, the Flow section draws
  `merge_throughput.bottleneck_metrics` (imported, never copied): the
  critical-path lane as the plan's full set with each group's status,
  `bottleneck_check.judge`'s lines, the metrics table (a source it cannot read
  is UNAVAILABLE with its reason, never a zero, and never the UNAVAILABLE
  page), merge-wait per PR and skips per batch (latest 8). `--train-log PATH`
  names the live `train.log` (`state_docs.py --train-log`, which the beat's
  `plan-beat` row passes from the overlay's `train_log`); `--no-flow` draws no
  flow metrics. Its mutants are in
  `dev/audit/harnesses/r10_outside_intake_p2_mutants.py`.
- Round phases (R11-PRE-PLAN-RENDER): below the group lanes the page draws
  the round's phases file, `dev/programme/round<N>/phases.json`. It is
  `--phases FILE`, else the file of the plan's own round
  (`discover(..., round_n=plan.generated.round)`), and the highest-numbered
  one only when the plan names no round. It is drawn through
  `tools/audit/seat/plan_phases.py`: every playbook phase in the playbook's
  order on the plan's time axis (the file's own under `plan_phases.py
  --html`), with status, started, finished, the
  planned window and its basis, entry and exit, and the open phases' items. A
  phase the file omits is drawn not started; a date the file does not carry
  is a dash. `plan_phases.py --check FILE` lints the file (unknown status or
  phase, out of order, waiting on nothing named, a non-ISO date, a date on a
  not-started phase, a finished date on a phase not done, a forecast with no
  basis: exit 1); an invalid file draws PHASES UNAVAILABLE and leaves the rest
  of the page standing. `plan_phases.py --phases FILE --html OUT` draws the
  section alone as a page, for a round with no plan yet. The file is named on
  the page by its checkout-relative path, never a host path. Its mutants are
  the `phases-*` entries of `dev/audit/harnesses/r10_plan_page_mutants.py`.
- Layout and token capacity (tvofi 2026-12-07): a compact header first (the
  closure as a stat tile, beside the approved plan's and the critical
  path's length and slack), then the capacity strip, then the swimlanes; the
  counts, phases, issues chart, flow and every table follow. Self-contained:
  system font stacks, no external font or CDN. Tables have sticky headers,
  zebra rows and hover, numbers right-aligned in tabular figures. When
  plan.json carries `capacity` (`replan.py --capacity`), the page shades each
  pause across the lanes with its reason, draws the capacity strip (the
  account per run window, the pauses, every reset, the measured burn and the
  instant it spends the account) and a Capacity allocation section: the
  groups a pause cuts, the groups that wait for the next window, and with
  `--group-costs` the per-window table (budget, overhead, estimated p50 and
  p90, what is left) and the cost model's per-class prior, recent, blended
  and sample count with its scale. Without `capacity` none of these render.
  Null control for the layout: `dev/audit/harnesses/r11_plan_page_inventory.py`
  before against after misses only the removed external font link.
- One closing date (R13-PLAN-one-date): the tile, the closing block, the
  capacity note, the issue chart, the next round's tab and the slots note all
  give `summary.closure` as a day, with its measured error beside it on the
  tile and the block, which `replan.py` alone computes, and no second date.
  The block under the header lists its parts in hours with their sources (the
  work listed, design notes owed, the weekly allowance, each account's use so far,
  the late groups still to come) and what is left either side of the closing
  stamp. The approved plan's date stands beside the live one, so that a slip
  shows. An input `replan.py` could not read is named there, and then the page
  draws no closing date, no closing stamp and no time for the work after it.
  The fixed terms are `tools/plan/durations.json`'s `closing`, one entry a
  round: a round without one has no closing date until its plan is approved and
  its entry is written. Its mutants are the `closing-*` entries of
  `dev/audit/harnesses/r10_plan_page_mutants.py` and of `replan.py --self-test`.
- Swimlanes on a phone and across pauses (tvofi 2026-12-07): the chart is
  never drawn narrower than its own width (so no lane is under 24 px) nor
  under `LANE_MIN_PX_PER_HOUR` px per hour; a narrower screen scrolls the
  timeline. A group's bar is one rect per `segments` entry `replan.py` writes
  under `--capacity`, so work the plan moved past a pause leaves a gap there,
  and the occupancy line counts only those segments; a plan without segments
  draws one rect per group.
