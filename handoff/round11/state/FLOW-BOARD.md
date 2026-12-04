# Flow board

Window ends 2026-12-04T05:42:26+00:00 (a function of the refs, not of when this ran). Takt 1.0 roster group per hour.

Sources: tree `origin/main`, roster `origin/handoff/audit-r11-roster`, bus `origin/review/*`

| measure | last 1 h | last 24 h |
|---|---|---|
| roster groups closed vs takt | 0 / 1.0 | 21 / 24.0 |
| fly-ins closed | 0 | 12 |
| main moves: group-carrying / record / roster-edit / fly-in | 3 / 0 / 0 / 0 | 32 / 2 / 0 / 12 |
| first-pass fix-review yield | 0/1 (0.00) | 16/30 (0.53) |
| blocked-class mix | platform-defect:1 | absorb-verify:3, architecture-unsound:1, ci-red:5, class-open:3, head-moved:1, introduced-red:1, mutation-survivor:1, mutation-vacuous:1, platform-defect:1, test-gap:1, test-kernel-dependent:1, tests-unpinned:2 |
| lead time per size (h, n/p50/max) | L n=1 p50=8.32 max=8.32; M n=1 p50=33.88 max=33.88; S n=1 p50=4.92 max=4.92 | L n=8 p50=16.76 max=28.66; M n=16 p50=14.40 max=33.88; S n=8 p50=15.05 max=18.05 |

### WIP by flow lane (snapshot at the window's end)

| A critical path | B product | C process | F fly-in |
|---|---|---|---|
| 2 | 32 | 0 | 0 |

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
