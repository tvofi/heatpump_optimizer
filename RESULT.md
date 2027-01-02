INCOMPLETE

Live review of R13-NZONE-PUBLISH, as of 01:30Z on 2 January. The head is not frozen: no verdict yet.
Head read: 92b07e15ada519d6e0157bc73fe6494595f50bb4 (01:08Z). Its production code is that of a74a6be3df082e26c979d6823b38a65fb6b57aeb but for two comments, so the runs at that head stand for it. Merge base: 4989674191b5ee3234660bd0163b33c0d2ca9c96.

Findings (times, heads and how each was closed: FOUND.tsv)
- F1, blocking, settled: a zone's target and floor were the figures at home while away, in economy, with an open window and on a holiday.
- F2, note, open by design: in a house made on the options page every zone after the first is published as modelled beside its working thermometers. The cause is on main (D17-s1-03) and belongs to R13-SEAM-READINGS. Whoever lands second owes the rows an age for a mean of rooms.
- F3, note, settled: the diagram editor's verdict named a zone by its id.
- F4, note, settled: from the 17th zone on a box could not stay where it is drawn.
- F5, note, settled: the card guide's words on the dashed lines, the tooltip and the zone's box.
- F6, note, settled: a ledger row without its line.
- F7, note, settled: the POSITION_PLACES comment that D5-s4-01 asks to correct.
- F8, note, settled: the eight new checks never read a later zone without a thermometer of its own, the only kind the options page makes. The ninth does, and fails when inputs.py:1557 is broken.
- F9, note, open: of the absorbed R12-NZONE-CYCLE-SURFACE two pieces are not in the head, one a temperature sensor per zone. BODY.md owes their names and the reason.

Runs at a74a6be3df (probes/; the old head 7b4dcd934e6 or the merge base beside them)
- p10: 48 moments (1, 3, 8 zones; day, night; home, economy, open window, holiday, four kinds of away): 0 rows differ from the solve, 42 before.
- p23: 224 houses, no zones and three, with 14 states of the holiday calendar and 8 of presence and return, odd ones included: none raises, every row is the solve's.
- p15: 2, 3, 8, 17, 20 and 32 zones, three languages: every box on a place of its own after Tidy, none moved by the drawing, no id in the verdict.
- p11, p14: 19 kinds of house (no tank, buffer, valve, wood, one and two floors, no indoor sensor, a silent one): rows, ids, order and series agree; 228 card pages without a hole.
- p21, null control with the clock held still: 12 houses without zone groups, 62 to 65 sensors each: 0 values differ from the merge base. Two houses with groups: only `zones` and `zone_forecast` are new, on the space plan sensor.
- p12, p25: a zone nothing reads starts at the house's temperature after a restart, marked as not measured. Before the first cycle every row says "not measured".
- p19: a zone's own thermometer that is late, silent, a word, out of range or in °F: the row shows what the solver holds, in all 17 cases.
- p3: 32 zones: the rows 6,787 bytes, 8,691 with the longest names; the largest recorded set of attributes 2,872 of 16,384. `zone_forecast` alone is 18,488 bytes at 32 zones, and is not recorded.
- p4: the card of v12.0.0 shows the rows as today's does; the card of v11.3.1 draws no zone boxes or lines and no hole.
- p7, p22: added, renamed and removed between two plans: until the next plan a renamed zone keeps its old name and target, an added one has no row yet, and removed ones leave rows that the card does not draw once no zone is left. Right in every case after it.
- p17: names typed twice, 40 characters long, without a Latin letter, like a place, with markup: ids differ, every box position is accepted.
- p16: the payload's CPU per build 1.37 to 1.44 ms without zones, 1.32 to 1.79 with 8, 1.43 to 3.10 with 32. p20: the card's drawing costs the same as at the merge base.
- The finder's probe of D5-s4-01: 1 at the merge base, 0 at the head. stale.py: no ledger row without its line. The structure budgets move only down.
- mini9.py, the group's nine new checks alone at 92b07e15ad: 9 of 9 pass. On the production code of 7b4dcd934e6 the check of F1 fails (mini.py, the eight of then).

Joined with 35 branches in flight (heads of 00:42 to 00:55Z), for whoever lands second
- On 29 joined trees the eight checks of a74a6be3df pass; on 23 of them p10 was run too, and no row differs.
- R13-SEAM-FEEDS, R13-SOLVE-INPUTS: git joins them without a conflict, but the group's new test stops there. It sets `_prices`, now `_price_feed.rows`, and calls `_solve_hubs(96, banded=True)`, now without `banded`. With those two lines changed all eight pass and p10 finds no difference (joined.py).
- Conflicts in code: R13-SEAM-READINGS (read_groups and its callers, see F2), R13-HONEST-SAVING (the card), R13-CALENDAR-AND-SMALL (the plan sensor's attributes: its `_house_attributes` belongs once in `_common_attributes`). R13-GATE-TEST-BOX conflicts in one recorded closure and was not run.

Read to the end, every changed line with its callers and readers
- rooms.zones_published, away.held_at, inputs.read_groups and its two callers, published_plan._zone_columns, the sensor's attributes and what it keeps from the recorder, the service's schema and its handler, the card from the attributes to the chart, tooltip, setup, process and Health pages, the tests and fixtures of the group, its entry in the plan and the older design it takes over.
- Docs searched for zone, floor, dashed, tooltip, position, attribute: README.md, docs/, services.yaml, the strings. Nothing left that the change makes false.

Not done
- The scoped gate, the closures and the structure check at a frozen head. The 12 new mutation sites without a ledger row (named in the message of F8), as mutants but for inputs.py:1557: they waited for the load all night. The commits after 92b07e15ad, if any.

For whoever works there next, not sent
- sensor.py `_EXTRA_KEYS`: "merged last" is no longer true on the path with a plan.
- The house's own `min_temperature` stays the configured floor in economy and with an open window, where the zone rows show the solve's.
- A new zone's box on the setup page shows its id until the next plan; the card's own test expects that.
