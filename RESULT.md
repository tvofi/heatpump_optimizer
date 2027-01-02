INCOMPLETE
R13-CARD-DRAWINGS, live review. Branch handoff-wip/r13-card-drawings, head read ff16b16703b70d0355d73057e24870c47b7fc7c0, which its fixer has not named frozen; merge base 4989674191b5ee3234660bd0163b33c0d2ca9c96. So no verdict yet. Seven findings sent (FOUND.tsv): 1 to 5 settled, 6 and 7 open notes. Nothing blocking of mine is open at this head.
Docs: one sentence, finding 7.

Open
6. Note, new with the narrower column. Setup drawing at 320 px: the Finnish title "4-tie-sekoitusventtiili (manual)" runs 5 px over the right edge of its box, in 6 of 26 houses; the rows wrap, the title does not.
7. Note. docs/dashboard-card.md:804, new in this branch, says of a phone that the layout editor "scrolls sideways". A finger there moves boxes and does not scroll (touch-action none, card :10286): at 390 px a pan on the drawing and one above it move it 0 px, and two of eight boxes stay out of reach, as at the base.

Settled by own runs (lines of custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js)
1. At 39abedb648, process view, returns of zone groups on each other. 26 houses: no two pipes with no end in common lie on each other, apart from 11 px at y=274.7 in one house without zone groups, which the base draws too (base 15 places).
2. At 39abedb648, setup drawing wider than its canvas at 320 to 390 px. House "two" at 320, 360 and 390 px and all 26 houses at 320 px, six languages, 186 cases: the drawing is as wide as the canvas; no cut row, no text on text, no box on box, nothing hidden; text 12 to 13 px.
3. At 39abedb648, layout editor by finger. At 390 px two of eight boxes are out of reach in every language, as at the base; at 1,024 px none.
4. At 2d0e3b02a9, an open drawing when only the window changes width. 1,280 to 700 px draws it again at 468 px in a 617 px canvas, nothing hidden, and back at 720 px; 390 to 844 px goes from 327 to 468 px. The same with a card column that keeps its width.
5. Lines no test noticed, 16 at 8946bc1f8b. 11 turn a test red at 39abedb648, 2 are gone from the card, the last three (:22468, :22538, :23523) each turn a test red at ff16b16703, control green. Six mutants of the lines new at 39abedb648 all turn a test red.
- The card script is the same at 2d0e3b02a9 and ff16b16703, and one observer line from 39abedb648.

Run again after the lanes changed
- Process view at ff16b16703: 274 figures against the payload by own calculation, none wrong; 234 cases, 26 houses, six languages, 1,280 and 390 px: every word as at the base, no text on text. Two words lie outside the viewBox, "Varmtvannssirkulasjon" and "Varmtvandscirkulation", at the base as well: that is the browser red "every rendered SVG shape and text lies within viewBox", so not this change's.
- tests/card.mjs whole at 39abedb648: exit 0, 2,514 checks.

Followed to the end and right at 8946bc1f8b, 26 houses (no tank, one, two, mixed, zones, a second heat source)
- Every number against its payload: 14,400 slot rows, 732 box facts, 2,640 zone figures, the replay numbers: none wrong.
- Setup drawing at 320, 390, 768 and 1,280 px, six languages, light and dark, 624 cases: no cut row, no text on text, no box on box, no pipe through a box; text 12 to 13 px (base 9.3 to 21).
- Words: the 4,495 whole at the base are whole at that head, 147 cut ones are now whole, none lost.
- Finders' counts, base to that head: cut rows 80 of 186 to 0 of 182; texts under 12 px 130 to 0; legend cells over 8 px 36 of 36 to 0; replay axis text from 10.27 to 30.14 px to 12 px.
- card_drift.mjs and the page pictures pass.

Left to do at the frozen head
- The delta from ff16b16703, and the whole of tests/card.mjs, card_drift and card_browser with the page pictures, which are running at ff16b16703.
- With R13-ASSISTANT-REMOVAL merged the page pictures fail (740 px recorded for the Setup page, 584 drawn): whichever lands second redraws setup-light.png, setup-dark.png and their two records, and merges tests/golden/card_claimed_drift.txt.
