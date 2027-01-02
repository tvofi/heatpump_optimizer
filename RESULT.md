INCOMPLETE
# Live design review of R13-FIRST-HOUR

Read at 15a071d81c of design/r13-first-hour-wip, the first full draft, over the prototypes of the ranking, the settings table and the card helpers. There is no design/r13-first-hour yet, so there is no verdict. As it stands points 1 (`class-open`) and 2 (`architecture-unsound`) would be `revise`. FOUND.md has every point with its evidence and the smallest change.

## Findings by weight
1. Every new home: neither the last setup page nor the box says whether the heat pump is steered. Without a switch or set-point the plan is only advice; with a switch it is steered from the first plan on. Run for the box, read for the pages.
2. Every home, when Home Assistant's frontend changes: `show_page` is unguarded and stands before the hand-back of the pump when a home is disabled or removed. Run with a frontend that raises: no hand-back step done. At the start it would keep every home from being set up (read, not run).
3. A home that takes the page: the card's own settings have no place there, so the planned family view cannot be switched on. Read.
4. Two homes, the second never started: its card on the page reads the first home's plan. Run on the card with the configurations the page would hand it.
5. Smaller: a page name that does not exist, one Hide for two homes, 14 days not written down as a decision, `setup_page.py` not named, an edge to R13-HELP-PAGE missing, pictures and printed lab results owed.
6. For R13-INPUT-RANKING: a house of zone groups with radiators only is advised a floor return sensor. Run and read.

## Followed and found right
The page waits for no prices, the second checklist goes, the empty ranking has a sentence, the open page follows its homes; the house that is ranked is the house that is set for zone groups, listed rooms and two floors (one setting each).
None of the results of x4-pages, e-input-ranking, e-all-well and x6-stores that were on origin at 01:29Z names this group.

## Corrected
My second sending said more than I had checked in four places (set-point in the first setup, the start and the switch in 2, the buttons in 4, the kinds of house). The third sending says at each point what was run and what was read.

## Not read, not run
The page and the box in a real Home Assistant (the designer's numbers are taken as given); the new front of R13-CARD-HOUSE, which at 76c4a1b833 still has today's tiles; five of six languages; the pre-fill of quick setup; the stop hook of `off_restore`.

Left: the designer's next head against points 1 to 5, the pictures, and the verdict once design/r13-first-hour exists.
