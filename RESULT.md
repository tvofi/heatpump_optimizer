INCOMPLETE
R13-CARD-DRAWINGS, live review. Branch handoff-wip/r13-card-drawings-wip, head read 8946bc1f8b439870631d4e598b52e3d29f9cfa51, merge base 4989674191b5ee3234660bd0163b33c0d2ca9c96. No frozen head yet, so no verdict. Findings with their state: FOUND.tsv.

Open, blocking at 8946bc1f8b
- 1: process view, card :19398-19406. Returns lie on each other in houses of zone groups on a direct layout: two zones and three zones 45 px at x=702, five zones 203 px at y=380. The rule of tests/card.mjs:17885 is no collinear overlap.
- 2: setup drawing in one column, card :7395-7396. Wider than the canvas on phones: 360 px window German 33 px, Swedish 17; 390 px German 5; 320 px German 72, Swedish 56, Danish 24, Norwegian 16. Readings are cut ("187" for 1870.0 W).
- 3: layout editor on a phone by finger, card :7394 with :10276. At 390 px five of eight boxes are out of reach in Swedish, German, Norwegian and Danish, two in English and Finnish as at the base; no pan scrolls the drawing.

Followed to the end and right (26 houses: no tank, one, two, mixed, 1 to 5 zone groups, floors, a second heat source, with and without hot water)
- Setup drawing, 624 cases (320, 390, 768, 1280 px, six languages, both themes): no row cut short, no text on text, no box on a box, no pipe through a box; text 12 to 13 px at every width (9.3 to 21 px at the base). Rows cut at the base: 80 of 186 in the finder's harness, none at the head.
- Words: 4,495 texts of the base stand whole at the head, 147 cut ones are whole now, none lost, none added.
- Numbers against the payload: 14,400 slot rows, 732 tank facts, 2,640 zone figures (name, temperature, target, lowest), the replay's axes and figures, and 274 figures of the process view (tiles, strip, volumes, electricity, heat) by my own calculation: none wrong.
- Process view: no supply on a return and no pipe through a zone at the head (both at the base); the 13 houses without zone groups are drawn as before; 234 cases with the same words at both ends.
- Savings replay: 12 px text and a 6 px gap in the legend at every width (82 to 109 px at the base); it follows a turned window.
- Finders' harnesses at both ends: slot_cuts 80 to 0, m3_svg_and_consistency 130 texts under 12 px to 0, findings legend gap 82 to 109 px down to 6 px.
- Runs at the head: card.mjs pass; card_drift 49 states moved and claimed, 1 identical; page pictures (P40) pass; the one red of card_browser (a Norwegian label past the process view's edge) is the same at the base.

Notes, not blocking
- 4: an open setup drawing keeps its width when only the window shrinks (up to 407 px hidden, German, 1280 to 700 px) until the next state update.
- Five-digit costs stand 1 px outside the replay's left edge.
- Finnish box titles pass the box border, "manual", "on" and "heating" are not translated, the setup drawing has no box for a second heat source: all as at the base.

Not settled
- Findings 1 to 3 at the fixer's next head; my own mutants of the card against the whole card.mjs are running.
- On the frozen head: delta, scoped gate, closures.
