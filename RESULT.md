Fix review: request-changes 1cc8529dce7461eb6549a16c97721d2a968b4162

R13-CARD-HOUSE steps 2 and 1, delta from 3db7703bb9. One blocking point, one phrase of the guide; the code and its checks hold. Probes named "own" are the reviewer's.

1. BLOCKING, contract: docs-false docs/dashboard-card.md: line 38 (new) says outdoors has "a lighter blue" than the price. True in the light card (4.1 and 5.8:1 on white), false in the dark one: outdoors #4b95e8 is the darker, the price #4fb3f0 the lighter (5.5 and 7.3:1 on the panel), as the guide's own plan-dark.png shows. Cure: "outdoors a blue of its own", or similar.
   Carry: R13-CARD-HOUSE
2. Note: docs/img/card/card-plan-chart.png, first picture of README.md and also on docs/index.html, still has the violet price, blue heating, red hot water and green house. No sentence is false by it, but it contradicts the guide and the legend. HPO_HERO_OUT draws it; best in the same push. The comment at docs/index.html:190 ("the card's green for the house") is out of date too.
   Carry: R13-CARD-HOUSE
3. Note: the approved design was not compared. No design/r13-card-house* ref or archive tag exists; HANDOVER.md says no ref holds it. The colours were judged against the body only; whoever has the design should compare them before the merge.
   Carry: R13-CARD-HOUSE
4. Note: tests/card.mjs:11701 says the light orange reads 4.3:1 on the dark panel; the check itself prints 4.41.
   Carry: dismissed: a comment's rounding, no effect

Colours (own; HA default, a Nord-like and a Solarized-like theme, darkMode on and off; plan page, also seen as deuteranope and protanope): heat, hot water, price, sun and heat price are told apart within each panel. Smallest distance among the five, in one panel: 15 (heat and hot water, dark, tritanope), where stripes and dash also part them. Across panels heat and sun come to 3 for a deuteranope, but the sun is dashed. Lines 3.9:1 or more on the light panel, 4.9 on the dark. The slot lanes are not striped; they carry names.
One place: heat, hot water and price are each one constant; no old shade is left in the card. Legend, guide text, its pictures and both figures agree, point 1 apart.
Picker icon, painted (own, 2 time fields, 8 pairings): 17:1 or more, text 13:1 or more. With the former ground: 1.0 to 2.1 wherever theme and mode differ. The other field kinds were not painted here; the suite computes them.
Golden hashes: with only the dark orange put back, both former dark hashes return exactly, so the change is only the new orange.
Mutants, 2 of the fixer's 7: dark heat as light, red; no stripes, red.
Whole runs: card.mjs green, card_browser.mjs green (grid in full), card_drift against 8cc5845e0bf 50 moved and claimed, 1 identical, structure.py green. VERSION untouched; merges cleanly with main 307d9a2dff. Not run: entities.py, archscore. Body: step 1's sentences hold; step 2's figures were not taken again.
Docs: series colours, stripes, sun without fill, field ground | blue, violet, purple, green, orange, red, pink, teal in README.md, docs, en.json, services.yaml | docs/dashboard-card.md:38
