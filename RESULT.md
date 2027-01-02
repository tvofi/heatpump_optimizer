INCOMPLETE
# Live design review of R13-FIRST-HOUR

Read at bbc14f77d9 of design/r13-first-hour-wip (before that at 4456bb57c5 and 15a071d81c), over the prototypes of the ranking and the settings table. There was no design/r13-first-hour, so there is no verdict. As it stands it would be `revise`: FOUND.md 2 is `architecture-unsound`, 1 and 5 are `class-open`. FOUND.md has every point with its evidence and the smallest change.

## Findings by weight (numbers as in FOUND.md)
- 2. Every home, when Home Assistant's frontend changes: the page's call is unguarded. When a home is disabled or removed it stands before the hand-back of the pump; run on the new draft with a frontend that raises, no hand-back step is done. It now also stands in the integration's start, where the same error keeps every home from being started (read in Home Assistant 2025.6.3).
- 1. A new home with a switch is steered from the first plan on and is not told before the press. The source chosen for "nothing steers" also counts the circulation pumps and a disinfection that writes, so such a home would not get the line. Read.
- 3. A home that takes the page: the card's own settings have no place there, so the planned family view could not be switched on. Read.
- 4. Two homes, the second never started: its card on the page reads the first home's plan. Run on the card of the earlier draft with the configurations the page would hand it.
- 5. A house of zone groups with radiators only is told to add a floor return sensor, and now gets a row for it. Run on the new draft. The gate came from R13-INPUT-RANKING and is now `emitters.floor_heated` here: tell both groups.
- 6. Smaller: one Hide for two homes, 14 days not written down as a decision, `setup_page.py` not named, R13-HELP-PAGE not among the predecessors, pictures owed before an approve.

## Settled in bbc14f77d9 by the designer's own work
The line "Nothing steers your heat pump yet" on the last page and the card, the printed results, the row for the floor loop. The designer had not seen this review by then: its note says the branch was empty at 01:34Z. That was my first sending; the files were on origin from 01:36Z at the latest.

## Followed and found right
- Run: zone groups (3 and 8), listed rooms, two floors by sensor and a heat curve, 110 to 353 of 512 subsets each: one list of three, no wrong tick. On the earlier draft, one setting each: the house that is ranked is the house that is set.
- Read: the page waits for no prices, one checklist is left, the empty ranking has a sentence, the open page follows its homes, an unticked box still gives the steps, homes from before this version get no page and no box.
- None of the results of x4-pages, e-input-ranking, e-all-well and x6-stores that were on origin at 01:29Z names this group.

## Corrected
My second sending said more than I had checked in four places (set-point in the first setup, the start and the switch, the buttons, the kinds of house). Since the third, each point says what was run and what was read.

## Not read, not run
The page and the box in a real Home Assistant (the designer's numbers are taken as given); the new front of R13-CARD-HOUSE, which at 76c4a1b833 still has today's tiles; five of six languages; the shutdown job of `off_restore`; `help_page.paths`, which needs its own group's tree to run.

Left: the designer's answer to points 1 to 6, the pictures, and the verdict once design/r13-first-hour exists.
