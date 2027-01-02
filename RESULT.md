INCOMPLETE
R13-CARD-DRAWINGS, live review. Branch handoff-wip/r13-card-drawings, head read 39abedb648d02635d69bdfd235d84b17e5f53b6e, which its fixer calls not done; merge base 4989674191b5ee3234660bd0163b33c0d2ca9c96. Not frozen, so no verdict. Six findings sent (FOUND.tsv): 1, 2 and 3 settled at 39abedb648, 4 and 6 are open notes, 5 is down from 16 lines to 3.

Open (lines of custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js)
4. Setup drawing, :22850-22862, note. An open drawing keeps its width when only the window's width changes, until the next state update. STATE.md says the card now observes document.documentElement and names a test "only the window changes width"; neither is in the commit. Own run at 39abedb648: 1,280 to 700 px keeps 720 px in a 617 px canvas, 10 texts out of sight, up to 71 px (English); 390 to 844 px keeps 327 px. At the base the drawing scales with the window.
5. Blocking, 3 of 16 left. Each of these lines can be taken out alone and every test of the group stays green: :22468 (an arrow key moves a box in the authored columns), :22538 (tidying on the authored widths), :23521 (the editor takes over the drawn frame). Of the other 13, 11 now turn a test red and 2 are gone from the card. Six mutants of the lines new at 39abedb648 all turn a test red. tests/card.mjs whole at 39abedb648: my run had not ended when this was written.
6. Setup drawing at 320 px, note, new with the narrower column. The Finnish title "4-tie-sekoitusventtiili (manual)" runs 5 px over the right edge of its box, in 6 of 26 houses; the rows wrap, the title does not.

Settled at 39abedb648 by own runs
1. Process view, returns of zone groups on each other. 26 houses: no two pipes with no end in common lie on each other, apart from 11 px at y=274.7 in one house without zone groups, which the base draws too (base 15 places).
2. Setup drawing wider than its canvas at 320 to 390 px. House "two" at 320, 360 and 390 px and all 26 houses at 320 px, six languages, 186 cases: the drawing is as wide as the canvas; no cut row, no text on text, no box on box, nothing hidden; text 12 to 13 px.
3. Layout editor by finger. At 390 px two of eight boxes are out of reach in every language, as at the base; at 1,024 px none.

Followed to the end and right at 8946bc1f8b, 26 houses (no tank, one, two, mixed, zones, a second heat source)
- Every number against its payload: 14,400 slot rows, 732 box facts, 2,640 zone figures, the replay numbers, 274 process view figures by own calculation: none wrong.
- Setup drawing at 320, 390, 768 and 1,280 px, six languages, light and dark, 624 cases: no cut row, no text on text, no box on box, no pipe through a box; text 12 to 13 px (base 9.3 to 21).
- Words: the 4,495 whole at the base are whole at that head, 147 cut ones are now whole, none lost.
- Process view: the 13 houses without zone groups are identical; in houses of zone groups no supply lies on a return and no pipe crosses a zone's box any more.
- Finders' counts, base to that head: cut rows 80 of 186 to 0 of 182; texts under 12 px 130 to 0; legend cells over 8 px 36 of 36 to 0; replay axis text from 10.27 to 30.14 px to 12 px.
- tests/card.mjs, card_drift.mjs and the page pictures pass. tests/card_browser.mjs has one red, "every rendered SVG shape and text lies within viewBox" (Norwegian "Varmtvannssirkulasjon"), with the same two cells at the base.

Left to do at the frozen head
- 4 and 5; the delta from 39abedb648; the whole of tests/card.mjs, card_drift, page pictures and card_browser there; words and numbers of the process view once more, since its lanes changed after 8946bc1f8b.
- With R13-ASSISTANT-REMOVAL merged the page pictures fail (740 px recorded for the Setup page, 584 drawn): whichever lands second redraws setup-light.png, setup-dark.png and their two records, and merges tests/golden/card_claimed_drift.txt.
