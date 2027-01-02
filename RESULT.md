INCOMPLETE
# Live design review of R13-FIRST-HOUR

design/r13-first-hour was frozen at 5662ca188ba1709378f79af44dfa6f65ecd471a1 between 01:47Z and 01:49Z, after my last full reading (bbc14f77d9), so there is no verdict here. I read most of what changed in its note and did not review its prototype. FOUND.md has every point with its evidence, as it stood at bbc14f77d9.

## My points in the frozen note (numbers as in FOUND.md, heaviest first)
- 2, the page could stop the hand-back of the pump and every home's start: taken up in the text. `show_page` stands last at disable and removal, and what Home Assistant refuses is a warning. To check in the prototype: that the registration of the card's files in `async_setup` cannot stop the start either.
- 1, steering: taken up. One sentence, one owner, three places, both ways round; `paths` is asked only for what heats; the box stays until something steers the pump.
- 4, a home that never started got another home's plan: taken up, one line in its place.
- 5, zone groups with radiators only were told to add a floor return sensor: taken up, `floor_heated` asks each group's own `emitter_kind`.
- 6: Hide goes by home, the 14 days are gone, R13-HELP-PAGE is a predecessor.
- 3, the card's own settings cannot be reached on the page: it takes "the card's own defaults". Whether the note tells R13-FAMILY-VIEW what that means for it I have not read.
- New, by reading: the steps now hang on the key `card_page`. A home from before this version that ticks the page in the settings gets the key, and with it a new home's steps. Say whether that is meant.

## Followed and found right, at bbc14f77d9 or before
- Run: zone groups (3 and 8), listed rooms, two floors by sensor and a heat curve, 110 to 353 of 512 subsets each: one list of three, no wrong tick. On the earlier draft, one setting each: the house that is ranked is the house that is set.
- Read: the page waits for no prices, one checklist is left, the empty ranking has a sentence, the open page follows its homes, an unticked box still gives the steps.

## Not read, not run
The frozen prototype; the page and the box in a real Home Assistant (the designer's numbers are taken as given); the new front of R13-CARD-HOUSE; five of six languages; pictures, which the contract asks for before an approve.

Left: the verdict on 5662ca188b by a reader of its prototype: the guard around the card's files, the family view, older homes that tick the page, the pictures.
