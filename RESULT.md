INCOMPLETE

Live review of R13-NZONE-PUBLISH, as of 00:35Z on 2 January. The head is not frozen: no verdict yet.
Head read: a74a6be3df082e26c979d6823b38a65fb6b57aeb. Merge base: 4989674191b5ee3234660bd0163b33c0d2ca9c96.

Findings (times, heads and how each was closed: FOUND.tsv)
- F1, blocking, settled: a zone's target and floor were the figures at home while away, in economy, with an open window and on a holiday.
- F2, note, open by design: in a house made on the options page every zone after the first is published as modelled beside its working thermometers. The cause is on main (D17-s1-03) and belongs to R13-SEAM-READINGS. Whoever lands second owes the rows an age for a mean of rooms.
- F3, note, settled: the diagram editor's verdict named a zone by its id.
- F4, note, settled: from the 17th zone on a box could not stay where it is drawn.
- F5, note, settled: the card guide's words on the dashed lines, the tooltip and the zone's box.
- F6, note, settled: a ledger row without its line.
- F7, note, open: the POSITION_PLACES comment that D5-s4-01 asks to correct (topology.py:742-757, services.py:247-248).

Runs at a74a6be3df (probes/; the old head 7b4dcd934e6 or the merge base beside them)
- p10: 48 moments (1, 3, 8 zones; day, night; home, economy, open window, holiday, four kinds of away): 0 rows differ from the solve, 42 before.
- p15: 2, 3, 8, 17, 20 and 32 zones, three languages: every box on a place of its own after Tidy, none moved by the drawing, no id in the verdict.
- p11, p14: 19 kinds of house (no tank, buffer, valve, wood, one and two floors, no indoor sensor, a silent one): rows, ids, order and series agree; 228 card pages without a hole. A house without zone groups is unchanged in every sensor and on every page (null control).
- p12: a zone nothing reads starts at the house's temperature after a restart, marked as not measured, on main in the solver too.
- p19: a zone's own thermometer that is late, silent, a word, out of range or in °F: the row shows what the solver holds, in all 17 cases.
- p3: 32 zones: the rows 6,787 bytes, 8,691 with the longest names; the largest recorded set of attributes 2,872 of 16,384. `zone_forecast` alone is 18,488 bytes at 32 zones, and is not recorded.
- p4: the card of v12.0.0 shows the rows as today's does; the card of v11.3.1 draws no zone boxes or lines and no hole.
- p7: added, renamed and removed between two plans: until the next plan a renamed zone keeps its old name and target, an added one has no row yet, a removed one's row stays; right in all six cases after it.
- p17: names typed twice, 40 characters long, without a Latin letter, like a place, with markup: ids differ, every box position is accepted.
- p16: the payload's CPU per build 1.37 to 1.44 ms without zones, 1.32 to 1.79 with 8, 1.43 to 3.10 with 32. p20: the card's drawing costs the same as at the merge base.
- The finder's probe of D5-s4-01: 1 at the merge base, 0 at the head.
- The group's eight new checks alone: 8 of 8 pass; on the production code of 7b4dcd934e6 the check of F1 fails and seven pass.
- stale.py: no ledger row without its line. The structure budgets move only down.

Read to the end, every changed line with its callers and readers
- rooms.zones_published, away.held_at, inputs.read_groups and its two callers, published_plan._zone_columns, the sensor's attributes and what it keeps from the recorder, the service's schema and its handler, the card from the attributes to the chart, tooltip, setup, process and Health pages, the tests and fixtures of the group.
- Docs searched for zone, floor, dashed, tooltip, position, attribute: README.md, docs/, services.yaml, the strings. Nothing left that the change makes false.

Not done
- The scoped gate, the mutation table, the closures and the structure check at a frozen head.
- The commits after a74a6be3df, if any.

For whoever works there next, not sent
- sensor.py `_EXTRA_KEYS`: "merged last" is no longer true on the path with a plan.
- The house's own `min_temperature` stays the configured floor in economy and with an open window, where the zone rows show the solve's.
- A new zone's box on the setup page shows its id until the next plan; the card's own test expects that.
