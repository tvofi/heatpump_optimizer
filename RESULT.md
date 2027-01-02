INCOMPLETE
R13-CARD-DRAWINGS, live review. Branch handoff-wip/r13-card-drawings, head read 2d0e3b02a92ec666ae497aead9d62472d0cfe483, which its fixer calls not done; merge base 4989674191b5ee3234660bd0163b33c0d2ca9c96. Not frozen, so no verdict. Six findings sent (FOUND.tsv): 1 to 4 settled, 5 down from 16 lines to 3, 6 an open note.

Open (lines of custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js at 2d0e3b02a9)
5. Blocking, 3 of 16 left. Each of these lines can be taken out alone and every test of the group stays green: :22468 (an arrow key moves a box in the authored columns), :22538 (tidying on the authored widths), :23523 (the editor takes over the drawn frame). Of the other 13, 11 now turn a test red and 2 are gone from the card. Six mutants of the lines new at 39abedb648 all turn a test red.
6. Note, new with the narrower column. Setup drawing at 320 px: the Finnish title "4-tie-sekoitusventtiili (manual)" runs 5 px over the right edge of its box, in 6 of 26 houses; the rows wrap, the title does not.

Settled by own runs
1. At 39abedb648, process view, returns of zone groups on each other. 26 houses: no two pipes with no end in common lie on each other, apart from 11 px at y=274.7 in one house without zone groups, which the base draws too (base 15 places).
2. At 39abedb648, setup drawing wider than its canvas at 320 to 390 px. House "two" at 320, 360 and 390 px and all 26 houses at 320 px, six languages, 186 cases: the drawing is as wide as the canvas; no cut row, no text on text, no box on box, nothing hidden; text 12 to 13 px.
3. At 39abedb648, layout editor by finger. At 390 px two of eight boxes are out of reach in every language, as at the base; at 1,024 px none.
4. At 2d0e3b02a9, an open drawing when only the window changes width. 1,280 to 700 px draws it again at 468 px in a 617 px canvas, nothing hidden, and back at 720 px; 390 to 844 px goes from 327 to 468 px. The same with a card column that keeps its width.
- tests/card.mjs whole at 39abedb648: exit 0, 2,514 checks. From there to 2d0e3b02a9 one observer line and its test are added.

Followed to the end and right at 8946bc1f8b, 26 houses (no tank, one, two, mixed, zones, a second heat source)
- Every number against its payload: 14,400 slot rows, 732 box facts, 2,640 zone figures, the replay numbers, 274 process view figures by own calculation: none wrong.
- Setup drawing at 320, 390, 768 and 1,280 px, six languages, light and dark, 624 cases: no cut row, no text on text, no box on box, no pipe through a box; text 12 to 13 px (base 9.3 to 21).
- Words: the 4,495 whole at the base are whole at that head, 147 cut ones are now whole, none lost.
- Process view: the 13 houses without zone groups are identical; in houses of zone groups no supply lies on a return and no pipe crosses a zone's box any more.
- Finders' counts, base to that head: cut rows 80 of 186 to 0 of 182; texts under 12 px 130 to 0; legend cells over 8 px 36 of 36 to 0; replay axis text from 10.27 to 30.14 px to 12 px.
- card_drift.mjs and the page pictures pass. tests/card_browser.mjs has one red, "every rendered SVG shape and text lies within viewBox" (Norwegian "Varmtvannssirkulasjon"), with the same two cells at the base.

Left to do at the frozen head
- 5; the delta from 2d0e3b02a9; the whole of tests/card.mjs, card_drift, page pictures and card_browser there; words and numbers of the process view once more, since its lanes changed after 8946bc1f8b.
- With R13-ASSISTANT-REMOVAL merged the page pictures fail (740 px recorded for the Setup page, 584 drawn): whichever lands second redraws setup-light.png, setup-dark.png and their two records, and merges tests/golden/card_claimed_drift.txt.
