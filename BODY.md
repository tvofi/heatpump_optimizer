The dashboard card wrote numbers with a fixed point and clocks in the language's usual form, whatever the reader's Home Assistant profile says. Chart text took its colour from the theme while the ground under it followed the dark-mode switch. And several small rules were spelled out at each use, which the new house card would have copied again.

- **Numbers and clocks** follow the profile's number and time format. A percentage is written one way in each language, and the German receipt keeps its capitals. A price under 0.20 per kWh has three decimals, so prices in euro no longer merge in the tooltip or on the axis.
- **Text and its ground come from one switch**: the chart's marks and lane labels with the whole drawing's ground, and the what-if panel's status words with their own. Dashed lines are drawn at full strength. Receipt figures stay on one line with their unit.
- **The chart's current temperature says its own unit**, and the recorded past of a household in °F is converted to the plan's °C.
- **A step runs from 0.1 kW of both circuits together**, and one circuit carries part of it above 0.05 kW: the program's two limits, and a test compares the card's numbers with them.
- **Shared blocks**: one helper each for a button's name, the lane strip's position, the layout editor's open edit, the three remove buttons, and the number, span and object tests.

Visible to an English reader without a profile format: amounts from 1,000 up are grouped, and the learned-gains text gives the hour as `06:00 AM`, and the replay chart as `6 AM`.

Cures the last live part of #4753, the chart's temperature unit. That issue rolls up a class and is closed by the roster, not by this change.

Closes #5123
Closes #5281
Closes #5288
Closes #5291
Closes #5294
Closes #5295
Closes #5302
Closes #5305
Closes #5398
Closes #5409

Includes R13-CARD-DRAWINGS, which goes first.

## Head

512df56888d5ffb882c6e9a288238815ca29b830

## Mutation proof

With main's card, the first seven of the new checks in `tests/card.mjs` go red and the block then stops at the formatter main does not have. So do the chart and status-word checks of `tests/card_browser.mjs` in the pairings of theme and dark mode where the finders measured them. 31 hand mutants of the changed lines, one at a time, each turn a check red; the unmutated card passes. Three examples:

```
number format ignored          FAIL  D4-s1-02: each number and clock choice of the Home Assistant profile is followed
history left in °F             FAIL  #4753: the recorded past of a °F household is drawn in the plan's °C, and a hole stays a hole
dearer without its own ground  FAIL  D4-s3-71: every status word of the what-if panel brings the ground of its own role
```

`const RUNNING_KW = 0.05;` put back turns `tests/features_surface.py` red: "the card calls a step running from the program's own least draw".

A later review point, that 0.1 kW for each circuit hides steps the program counts as heating, added checks that are red on the card as it stood before it: the editor's slots, the cost, the tooltip's idle explanation and the shared step. Three more hold single sites, each red on its own fault: the hatched band, the hover's hot-water steps and the last and next run lines.

The finder's proof scripts, steps heating that the card does not draw, before that point and now:

| plans | before | now |
|---|---|---|
| 64 one-step plans, space and hot water | 20 and 20 | 0 and 0 |
| 50 stored plans (3 864 steps), draws as published | 7 | 0 |
| steps drawn as heating that the program does not count | 0 | 0 |

On the stored plans' unrounded draws 2 steps remain: a draw between 0.05 and 0.055 kW is published as 0.05.

## Null control

- The shared blocks alone (the first commit) move 49 drawn states, by blanks between attributes and nothing else.
- 992 houses from `tests/plant_cells.py`, in three views each, for an English reader, with this group's change alone: 2976 of 2976 are as on main, beside the style sheet, those blanks and the chart's declared colours. The same comparison with a Swedish reader moves, so it can see a change.
- In a matched theme every text and mark passed before and passes now.

## Figures

The finders' harnesses, main against this branch. The count of parted figures reads either kind of blank, which the finder's own did not:

| finding | main | here |
|---|---|---|
| texts with a decimal point in Danish, German, Finnish, Norwegian, Swedish | 223 each | 2, 2, 0, 0, 0 |
| AM/PM texts with a 24-hour profile | 313 | 0 |
| worst error of a hovered price in euro | 42.9 % | 1.2 % |
| receipt figures parted from their unit at 375 px | 20 of 96 | 0 |
| percent styles in English, Swedish, German | 2 each | 1 each |
| German nouns in lower case | 5 | 0 |
| dashed lines under 3:1 | 8 | 0 |
| what-if status words under 4.5:1, lowest | 4, 2.39 | 0 |
| chart marks under their floor, lowest | 11, 1.06 | 0 |
| step powers the card and the program judge differently | 5 of 10 | 0 |

On a phone, in Roboto at 320, 360, 375 and 390 px, in seven languages and currencies: main cuts the receipt's costs in 4 of the 28 cases, this branch in none, and the hours under the replay stand apart. At 360 px the table has at least 9 px to spare in the Debian build of Roboto; the check asks for 8.

The 2 left in Danish and German are `1.238 kWh`: a point that groups thousands, as those languages write it.

- Card copies: `python3 tools/audit/archscore/score.py --diff origin/main HEAD`
- Drawn states that move: `node tests/card_drift.mjs origin/main`

## Architecture score

Architecture score: dS +1.1979 IMPROVES

`card_clone_copies` falls from 38 to 16 and `card_rule_copies` from 12 to 3; both caps are lowered to those values.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
