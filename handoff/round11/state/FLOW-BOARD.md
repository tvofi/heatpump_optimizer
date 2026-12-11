# Flow board

Window ends 2026-12-11T09:58:11+01:00 (a function of the refs, not of when this ran). Takt 1.0 roster group per hour.

Sources: tree `origin/main`, roster `origin/handoff/audit-r11-roster`, bus `origin/review/*`

| measure | last 1 h | last 24 h |
|---|---|---|
| roster groups closed vs takt | 1 / 1.0 | 13 / 24.0 |
| fly-ins closed | 1 | 11 |
| main moves: group-carrying / record / roster-edit / fly-in | 1 / 0 / 0 / 1 | 17 / 3 / 0 / 11 |
| first-pass fix-review yield | 1/2 (0.50) | 9/17 (0.53) |
| blocked-class mix | ci-red:1, class-open:2, conflict:1, frozen-growth:1, head-moved:1, mutation-vacuous:1 | absorb-verify:2, ci-red:8, class-open:5, conflict:1, frozen-growth:1, head-moved:1, merge-conflict:3, mutation-vacuous:3, red-check:2, test-red:1 |
| lead time per size (h, n/p50/max) | S n=1 p50=33.75 max=33.75 | L n=8 p50=33.60 max=131.91; M n=3 p50=23.36 max=44.59; S n=5 p50=25.01 max=92.96; XL n=1 p50=99.73 max=99.73 |

### WIP by flow lane (snapshot at the window's end)

| A critical path | B product | C process | F fly-in |
|---|---|---|---|
| 1 | 24 | 7 | 0 |

## Rules

- every period is CLOSED at both ends: an event at exactly the window's start or end is counted, so the default window -- which ends at a ref tip's own committer time -- includes the tip's merge.
- roster groups closed: a group whose resume.stage enters roster_lib's DONE_STAGES in the period, counted per first-parent commit of the roster ref; takt is 1.0 group per hour, so the period's demand is its hours.
- fly-ins closed: a first-parent PR merge of the tree in the period whose branch maps to no roster group and is neither a record nor a roster edit.
- main moves: each first-parent PR merge of the tree in the period, by kind -- group-carrying (roster_lib's branch-to-group answer), record (--record-prefix), roster-edit (the merge's diff touches the roster directory), fly-in (the rest).
- first-pass yield: of the PRs whose FIRST bus verdict falls in the period, the share whose first verdict is `merge`; a PR whose first verdict predates the period is not judged in it.
- blocked-class mix: every blocked verdict in the period, by the class word its subject carries.
- lead time per size: merge time minus the earliest commit the group's branch carries, over group-carrying merges whose roster group names a size; n, p50 and max hours.
- WIP by lane: open roster groups at the window's end -- A when in the published critical-path set, F for roster lanes F/FLY, C for C/tooling, B otherwise. A ref that publishes no critical-path file puts no group on it; a file that is there and cannot be read is UNAVAILABLE.
- A source that cannot be read prints UNAVAILABLE with its reason; it is never a zero.
