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
