INCOMPLETE
# Live design review of R13-FIRST-HOUR

design/r13-first-hour was frozen at 5662ca188ba1709378f79af44dfa6f65ecd471a1 between 01:47Z and 01:49Z. I have read its note and, of its prototype, `__init__.py`, `frontend.py` and `emitters.py`, not the rest, so there is no verdict here. FOUND.md has the evidence: first what is open at the frozen note, then every point as it stood at bbc14f77d9.

## Open at the frozen note, heaviest first
- A. Every home, when Home Assistant's frontend changes: `async_setup` registers the card's files with no guard around the call. An error there keeps every home from being started, so none is controlled. The page's own call beside it has the guard. Read.
- B. A home from before this version that ticks the page in the settings gets the key `card_page`, and with it a new home's three steps. Read. Say whether that is meant.
- C. Zone groups with radiators only: the note asks each group's own kind, the patch does not yet. A fixer who starts from the patch tells them to add a floor return sensor. Run at bbc14f77d9, same text.
- D. Pictures are refused in the note; the review contract asks for them before an approve.

## Found while the design was made, and taken up in the frozen note
- The page's call could stop the hand-back of the pump when a home is disabled or removed. Run with a page that raises: before, no hand-back step was done; in the frozen prototype the hand-back is done.
- The first hour never said whether the pump is steered. Now one sentence, one owner, three places, and only ways that heat are counted.
- A home that never started showed another home's plan on the page (run on the card of the earlier draft). Now one line with its name.
- The card's own settings cannot be reached on the page: the note now tells R13-FAMILY-VIEW where its switch must be.
- Hide goes by home, no limit in days, the right menu name, the edge to R13-HELP-PAGE, `setup_page.py` off the list.

## Followed and found right
- Run at bbc14f77d9: zone groups (3 and 8), listed rooms, two floors by sensor and a heat curve, 110 to 353 of 512 subsets each: one list of three, no wrong tick. On the earlier draft, one setting each: the house that is ranked is the house that is set.
- Read: the page waits for no prices, one checklist is left, the empty ranking has a sentence, the open page follows its homes, an unticked box still gives the steps.

## Not read, not run
The rest of the frozen prototype, and the kinds of house on it; what the note itself lists as not in the prototype (the steering sentence, the checklist's removal, Hide per home, five of six languages); the page and the box in a real Home Assistant (the designer's numbers are taken as given); the new front of R13-CARD-HOUSE.

Left: the verdict on 5662ca188b, by someone who reads the rest of its prototype: A to D above, the flow, the card, and the pictures.
