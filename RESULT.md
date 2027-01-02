Fix review: merge 4fca91e5d5025e455d6a15dc4378147d3332b0b3

R13-CARD-HELPERS, live review against main 4989674191b. Merges without conflict into main 33fe6194ce6. FOUND.tsv lists what was sent and how each was settled; harness/ holds the commands.

## Scope
- The head holds R13-CARD-DRAWINGS at 8946bc1f8b4, its work in progress. That group had not handed off. If it hands off anything else, the verdict does not cover the difference.

## Run at this head by this seat
- card.mjs, card_drift.mjs (50 states moved and claimed, 1 identical), structure.py, doc_claims.py, features_surface.py, entities.py: pass.
- card_browser.mjs in Liberation Sans, where every committed picture height matches: one red, the Norwegian "Varmtvannssirkulasjon" outside the process drawing in M26_S6 at 375 and 768 px. Main is red on the same label in the same two views.
- The verifier's harnesses, main and head:
  - worst hovered price in euro 42.9 % and 1.2 %; a household tariff 19.7 % and 2.1 %
  - decimal points in Swedish, German and Norwegian 93 and 2, the 2 being German thousands
  - AM/PM texts for a British 24-hour profile 18 and 0
  - languages mixing percent styles 6 and 0; German receipt nouns in lower case 4 and 0
  - what-if words under 4.5:1 and chart kinds under their floor: up to 3 and 3 per pairing on main, 0 in all six pairings here
- Receipt in Roboto at 320, 360, 375, 390 px, six languages and a forint house: 0 of 28 cases cut; the replay's hours stand at least 6 px apart.
- The two caps the branch touches go down: 38 to 16 and 12 to 3.

## Own mutants
- Killed: the tiles without the indoor sensor in their inputs; the chart's reading always in °C.
- Survived, the code being right at each place: see notes 1 to 3.
- Not finished and not counted: dhwtitle, tankmin, lanewood, edge, editing, quietlist, woodedit, pctlang.

## Notes, none blocking
1. No check sees the process page's signature without the number and clock format (card.js, `missing, READER.key`).
2. No check sees the manual set-point note without the reader's number format.
3. No check sees the tooltip's shared kW written by another rule than its rows.
4. The new receipt check asks for 12 px to spare. Finnish at 360 px has exactly 12 in Liberation Sans and 9 in Debian's Roboto, where the check is red though nothing is cut. BODY.md's "at least 20 px" in Roboto did not repeat here. In DejaVu alone German and Finnish are cut by about 20 px.
5. The replay's cost axis runs 4 px past the left edge from 10,000 a day up, as "15 000".
6. In a wide fallback font the setup page's wood caption passes its box; this comes with the drawings, and main does not do it.

## Not run here
- The mutation table: no Python line of the package changes. Closures: recorded by their own job. The whole scoped gate at this head: the fixer ran it at an earlier state.
