Fields, tables and bars of the card stood on edges of their own: the two lists of time windows had different columns, some rows ran out of a phone's page, a wide table moved the whole page, and the chart began and ended away from the text around it. Everything in the card and in each page now stands between one left edge and one right edge. The dimensions' criteria ask for this at every width from 320 px.

- **Fields** share one rule and one set of columns in every list. The return time of the away box belongs to it, as do the wood fires and the silent windows. No row runs out of a phone's page.
- **Wide tables** on the savings page scroll in a box of their own, which the keyboard reaches, with a line above that says so. Its last column keeps one pixel of padding, because a browser scrolls a box by whole pixels only.
- **The calendar and clock icon** of a date or time field is seen in the dark card, where it was dark on dark. The field's ground, its text and the icon follow one switch, so it also holds for a dark theme that reports no dark mode.
- **Every control** of the pages meets the 24 px floor for a mouse and 44 px for a finger.
- **The chart** reaches from edge to edge. Lane names stand over their bars, and the zoom buttons of the enlarged view have a row of their own.
- **A wide table keeps its place** and the keyboard's focus when a new plan arrives.
- **On a phone the close button** stands on the title's row instead of under the page buttons.
- **The "now" label** of the chart turns to the left of its line where it would run out of the chart.
- **The receipt's bars** start and end together and no reason runs into its bar, amounts in the advice list stand in a column, and the notice about an unreadable scenario looks as the other notices.
- **The replay** makes room for a cost axis of five figures.
- **The process view** makes room for a label wider than reckoned. The Norwegian "Varmtvannssirkulasjon" stood outside the drawing.
- **The setup editor** shrinks its drawing on a narrow window, down to 560 px. A finger there drags boxes and cannot scroll: at 480 px two of six boxes lay out of reach, now none does.
- **Box titles** of the setup drawing wrap inside their box, which the longest German one needs at 320 px.
- **A junction dot** of the process view is drawn only where three pipes meet.
- **A plan sensor that is unavailable** keeps its place. Before, the card could take another heat pump's sensor while the integration restarted, if the sensor had been renamed.
- **The diagnostics button** led nowhere for a reader without administrator rights. That reader now gets a sentence that says who can download the file.

Closes #5284
Closes #5285
Closes #5286
Closes #5287
Closes #5290
Closes #5293
Closes #5306

## Colours

The card drew one thing in several colours. The price was blue on its tile and violet in the chart, planned heating was blue beside an orange mark for heat, and hot water was red in one panel and pink in the next. One colour now stands for one thing, in the light card and in the dark one.

- **Heat is orange**: planned space heating, the house's temperature and the card's heat marks. The dark card has a lighter orange of its own, 6.8:1 on its panel.
- **Hot water is plum**, its heating and its tank. Its heating is striped and its line dashed, so it is told from space heating without the colour. The stripes grow with the chart's text on a phone.
- **The price** in the chart has the blue of its tile.
- **The sun** is a dashed ochre line without a fill.
- **The heat price for rooms**, off until it is chosen, is a dark copper.
- **Outdoors** keeps its blue, so the process view's colours from cold to warm keep their cold end. Their warm end in the dark card is the new orange.

`docs/dashboard-card.md` says what each colour stands for. Its pictures and the README's first one are drawn again.

These are the first two steps of the house card, on top of R13-CARD-HELPERS and R13-CARD-DRAWINGS.

Known limits, not changed here. When a plan arrives, the keyboard's focus leaves a control of the plan page and goes to the page's tab. With nothing configured, and the page loaded while the home's own renamed sensor is unavailable, the card takes another heat pump's sensor and keeps it. The download of the diagnostics file on an iPhone has not been tried on a phone. A release of the hot water for disinfection is still published under the reason "safety"; a reason of its own needs lines in the optimizer module, whose size caps have no room.

At 320 px the editor shows the first column whole and part of the second. The third still needs a wider screen, as the guide says. At 375 px two of the editor's six boxes are out of a finger's reach too.

## Head

1b25bbbff2f251428fa98cd149599f30f4c5d4b8

## Mutation proof

The alignment check walks each page in six languages at 320, 375, 390, 520 and 1100 px, with a mouse and with a finger. With the base's card all six views are red: 114, 475, 81, 93, 120 and 108 faults. Ten hand mutants of the changed lines, one at a time: nine turn it red. The tenth lets the last column of a window's row follow its button, which has a fixed width, so the drawing is the same.

```
the away field leaves the one field rule      FAIL  18 faults: the return time looks unlike the time field
a table has no scroll box                     FAIL  15 faults: the page scrolls sideways by 127 px
each receipt bar has a grid of its own        FAIL  18 faults: the bars start at 117.6, 124.6, 131.6
```

Of the later parts, each check was red on the code before its change: the "now" label, the table's place, the close button's row, reasons 6 to 13 px into their bars, the junction dots (seven of eleven houses), the editor's width and the titles (the German four-way house with its 750 L tank).

Text of a wide table beyond its box's reach, over 40 letter spacings, English and Swedish, 360 px, two fonts: 56 of 160 cells without the pixel, 0 with it. The measurement itself is checked: a last column cut by 2 px has to be seen.

The two colour checks are red on the card before, in both themes: planned heating, the house's temperature, the tank and the price each had a second colour. Seven hand mutants of the colours, one at a time, each red:

```
hot water's area without its stripes         FAIL  hot water is striped in the chart
hot-water heating without its dash           FAIL  series sharing a draw style are separated by more than colour
one name for every stripe pattern            FAIL  no two of the chart's patterns share a name
the dark card's heat as in the light one     FAIL  heat is orange ... each in one shade per theme
the price violet again                       FAIL  the same check
the heat price for rooms in its old colour   FAIL  the same check, and the colour-blind test
the sun filled                               FAIL  the sun as a line without a fill
```

The field check is red in two of four pairings of theme and dark mode with the theme's own ground, and in all four with no colour scheme.

## Null control

- The card's colour-blind test is not changed: no two series of one panel are alike to a deuteranope, a protanope or a tritanope, in either theme. Space heating has no stripes.
- The process view's two golden drawings of the light theme did not move. Those of the dark theme did, by their warm end, and are recorded again.

- The unmutated card has no fault in any view, language or width.
- `every function of the card before the house is still there` lists the controls of the present card and opens each. It is green on the base and here.
- Twelve of the test houses, drawn before and after on a phone and on a wide dark screen, before the drawings group was merged in: the same parts, pipes and readings.

## Figures

The finders' harnesses, before this step against this branch:

| finding | base | here |
|---|---|---|
| advice rows without a price that run out of the page | 12 | 0 |
| lowest control, mouse pointer | 21 px | 24 px |
| table cells that scroll the whole page | 17, some in the setup assistant, which is gone | 0 |
| what-if fields out of the page at 375 px, widest | 97 px | 0 |
| receipt bars off their common start | 36 of 36 | 0 of 36 |
| properties in which the away field differs from the time field, light and dark | 3 and 4 | 0 and 0 |
| properties in which the scenario notice differs from the wood notice | 4 | 0 |

- Drawn states that move: `node tests/card_drift.mjs origin/main`: 50 states move and are claimed, the schema of the editor does not

## Architecture score

Architecture score: dS +0.0000 NULL

## Red checks

At this head none of the card's own. Seen on the way:

- The merge driver refused tests/golden/card_claimed_drift.txt when the day record, the write door and the hold list were joined: both sides had rewritten the three advisor states. Each of the three now keeps both reasons, and the count was measured again on the joined tree. The driver's refusal is the cheap detector; there is no cheaper one.
- `tests/closure.py no-copies` was red on the first joined tree: tests/config_flow_steps.py and write_door.py both had a function named `shows`. The test's helper is now `step_shown`, in the hold list's own branch, and the check is green.
- `layoutArrange` has a limit of 2 seconds and was red once on a server under load; it is green on the joined tree.

## Forward-carry

none

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
