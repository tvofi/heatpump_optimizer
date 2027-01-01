# R13-CARD-DRAWINGS state

Done
- Card: supply tees and zone risers for a house of zone groups; setup frame from measured width; replay from measured width; legend swatches.
- Finder harnesses on the new card: 0 cut rows, legend gap 6 px, replay text 12 px at four widths, no setup text under 12 px.
- Pipe geometry: 992 floor cells identical to main; 1536 zone-group cells: 0 supply-on-return, 0 two supplies on one line, 0 loose tees, 0 pipes through boxes.
- Tests added to tests/card.mjs (not yet run).
- Screenshots, seven houses, both themes, before and after.

Next
- Card tests at head and base, card drift, structure, no-copies, doc claims, scoped gate, closures, pins, archscore, body.

Ruled out
- Rewriting stored layout positions: they are kept in authored units and stretched when a column is wider.
