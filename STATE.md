# STATE R13-CARD-HOUSE

Base: handoff-wip/r13-card-helpers 4fca91e5d5025e455d6a15dc4378147d3332b0b3
Order: step 2, 1, 3, 4, 7, 6. Step 5 is held out of this group. One zone and two floors.
Each step ships alone; the next starts when the lead says so.

## Done

- Read: brief, design and its reviews, ADR-R13-012, HOT-FILES, the seven issues, the card at base.
- The finders' harnesses are laid out to run against the base and against the head.

## Step 2, one grid: the cut

Files: www/heatpump-optimizer-card.js; tests/card.mjs, tests/card_browser.mjs,
tests/golden/card_claimed_drift.txt; docs/dashboard-card.md and docs/img/card where a picture changes.

Tests first, each red at the base:

1. Browser, six languages at 320, 375, 390, 520 and 1100 px: in each block the fields start on one
   x and end on one x, and no field runs out of its page (#5287).
2. Browser: every block of the card and of each page shares one left and one right edge.
3. Browser, fine and coarse pointer: every control of each page meets the target floor, found by
   walking the page and not from a list (#5285).
4. Browser: a wide table scrolls in its own box, the page does not (#5286).
5. Browser: receipt bars start and end on one x (#5290); each unpriced advisor row wraps (#5284).
6. Browser: the away time field looks as the start-of-day field (#5293); the scenario notice as the
   other notices (#5306).
7. Chart: lane names stand over their bars, the plot reaches both edges, no label is cut.
8. A list of every function of the present card, each still reachable. Green at the base too.

Code, with the blocks already in the base:

- one rule for every time, date, number and select field (away box joins it)
- the floor list gains the four missing controls (`htmlTargetFloor`)
- one scroll box with its hint for wide tables, the process diagram's hint and `fitProcessHint` shared
- one notice rule; one window-row grid for silent and heating windows (`windowFieldsHtml`)
- lane geometry in `renderChart` with `laneLabelMarkup` and `laneRows`

## Carries of the group

| carry | step |
|---|---|
| `_resolve` may take another pump's plan sensor | 2 |
| refused download leads nowhere without admin rights | 2 |
| iPhone download unproven on a phone | needs a phone; named in the body |
| combi store drawn as one tank | 7 |
| release reason "disinfection" of its own | 2, own commit, if the backend part stays within its budget; else named |
| chart's "now" label in the reader's unit | cured in the base |

## Ruled out

- No second copy of a helper of the base. No split of the card file (ADR-R13-012).
- Numbers stay in the reader's locale; the design's fixed decimal point is not taken over.
- Colours (step 1), figures (3), folds (4), panels (6) and the house (7) are not in step 2.

## Where step 2 stands, 2 January 01:40 UTC

Code: refs/heads/handoff-wip/r13-card-house-wip at c0ad79e79b135c099c8bf99a489589165c382843. Not handed off; refs/heads/handoff-wip/r13-card-house does not exist yet.

Ran:

- Alignment check, six languages at 320 to 1100 px, in Liberation Sans: no fault (at 76c4a1b833, before the last process-view change). In DejaVu alone three remain on the plan page at 320 px, 4 to 7 px: a fallback font wider than any the card is made for.
- The finders' harnesses at both ends, same head: advice rows out of the page 12 to 0, lowest control 21 to 24 px, cells that scroll the page 17 to 0, widest field overflow 97 to 0 px, bars off their start 36 to 0, away field 3 and 4 to 0 and 0 properties, scenario notice 4 to 0.
- Ten hand mutants: nine killed; the tenth draws the same picture.
- Twelve test houses before and after, looked through: same parts, pipes and readings.
- card.mjs at 76c4a1b833: two red, both from the process width, changed since. Its process block was run again on the change; read the log before relying on it.
- card_drift against the base: 50 moved and claimed, 1 identical. structure: passed, no cap raised.

Of the helpers' review notes: 1, 2, 3 have a check each; 4, the receipt check sets every font's figures as wide as Roboto's, least slack 40 px; 5 is cured. 6 is left, in a fallback font only. The Norwegian process label: the drawing's width follows the glyphs; the browser suite has to confirm it.

Left, in this order:

1. Read the process block's log. Then the whole card.mjs and the whole browser suite at this head in Liberation Sans, which also draws docs/img/card again. The pictures in the branch are the old ones.
2. doc_claims, entities, features_surface, comment ratchet, no-copies, archscore against the base, the scoped pre-PR check.
3. R13-CARD-DRAWINGS: its reviewer has three findings open at 8946bc1f8b, and it has not handed off. Merge it when it does.
4. The commits as one series, BODY-step2.md, TITLE-step2.txt, RESULT.md; both drafts lie beside the logs on the server.

Named, not built: a reason of its own for a disinfection release, for which the structure caps have no room; the iPhone download, untried on a phone.

Next command, in the work folder on the server after its font environment is loaded:

    HPO_PAGES_OUT=$PWD/docs/img/card node tests/card_browser.mjs; node tests/card.mjs
