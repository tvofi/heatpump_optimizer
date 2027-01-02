INCOMPLETE

Live review of R13-NZONE-PUBLISH, as of 01:45Z on 2 January. The head is not frozen: no verdict yet.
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
- Not mine, open: message 9 in the fixer's box (01:06Z, from the trial of R13-CARD-HOUSE-ZONES, blocking for that card). The rows have no highest temperature, though the plan asks for limits, and a zone whose thermometer is silent has the same row as a zone without one. Both hold at 92b07e15ad by my reading of rooms.zones_published and ZoneView. My own runs compared target and floor only.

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

Joined with 35 branches in flight (their heads of 00:42 to 00:55Z) on a74a6be3df, in memory, nothing pushed: 31 joined and run, 4 conflict. One row per branch: JOINS.tsv

| run on the joined tree | result | branches (r13-) and heads |
|---|---|---|
| eight checks, p10, p19 | 8 of 8; 0 of 48 moments differ; 17 of 17 thermometer cases right | notices 01a849b88d, number-door 9b0071b298 |
| eight checks, p10 | 8 of 8; 0 of 48 moments differ | blueprints c31a33f6cc, cop-learner 06e7f77662, day-record 3ee691acdd, emitter-known e71bb6a2fc, freq-split-ready cfa21d5cc9, ha-rules ea9b43c2ed, help-page c226d3c9c0, hold-ledger 34d831aa89, hot-water-step f7668c0a80, hotfix-two-floor-valve fe00529166, learn-evidence 41318d0ff5, learner-laws 59395ad308, message-path b5d3054f28, one-engine-end 1bd25d5d7f, repairs-joined c30f79a4c5, seam-entities 9c4d8447c6, seam-lifecycle c0ea6fb6b4, settings-table ce2fe5ee84, solve-record 7e852f6f08, step-kernel 696222f63b, write-door ef20ecc172 |
| eight checks | 8 of 8 | assistant-removal 073a541268, comfort-money 6b675afc88, measures-honest b8605d7d6b, replay-home 7a86f62ecd, seam-speed 10b2321257, stress-guard 61c318de15 |
| eight checks, p10, one line of the group's new test changed | 8 of 8; 0 of 48 moments differ | seam-feeds e560bb5d76, solve-inputs 390f304b2c |
| none, a conflict | coordinator.py, inputs.py, thermal_learning.py | seam-readings 742df3265f |
| none, a conflict | the card | honest-saving c1bae4d094 |
| none, a conflict | sensor.py | calendar-and-small 5d799bbcb2 |
| none, a conflict | one recorded closure | gate-test-box 5ce30743b1 |

Who lands second owes
- R13-SEAM-FEEDS: the group's test sets `_prices`, there `_price_feed.rows`. R13-SOLVE-INPUTS: it calls `_solve_hubs(96, banded=True)`, there without `banded`. Git shows no conflict, and the test stops.
- R13-SEAM-READINGS: read_groups and its callers, and an age for a mean of rooms (F2). R13-CALENDAR-AND-SMALL: its `_house_attributes` once, in `_common_attributes`. tests/structure_budgets.json conflicts with almost every branch.

Read to the end, every changed line with its callers and readers
- rooms.zones_published, away.held_at, inputs.read_groups and its two callers, published_plan._zone_columns, the sensor's attributes and what it keeps from the recorder, the service's schema and its handler, the card from the attributes to the chart, tooltip, setup, process and Health pages, the tests and fixtures of the group, its entry in the plan and the older design it takes over.
- Docs searched for zone, floor, dashed, tooltip, position, attribute: README.md, docs/, services.yaml, the strings. Nothing left that the change makes false.

For whoever works there next, not sent
- sensor.py `_EXTRA_KEYS`: "merged last" is no longer true on the path with a plan.
- The house's own `min_temperature` stays the configured floor in economy and with an open window, where the zone rows show the solve's.
- A new zone's box on the setup page shows its id until the next plan; the card's own test expects that.

Left: the fixer's head is not frozen (its gate still ran at 01:31Z), so there is no verdict; the two missing keys of message 9; F9, a sentence in BODY.md; F2, with R13-SEAM-READINGS; at the frozen head the delta from 92b07e15ad, the scoped gate, the closures, the structure check and, as mutants, 11 new sites without a ledger row (away.py:524; inputs.py:1536, 1553, 1559; published_plan.py:96; rooms.py:150, 157, 167, 174; sensor.py:1511, 1514), none of which I ran, because the server's load never fell to the limit; p19 joined with R13-MESSAGE-PATH and R13-HOLD-LEDGER, which did not end in time; and the merge waits for a release step of the lead.
