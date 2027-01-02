Fix done: 512df56888d5ffb882c6e9a288238815ca29b830

R13-CARD-HELPERS on refs/heads/handoff-wip/r13-card-helpers, base main 4989674191b5. BODY.md and TITLE.txt are ready for the pull request.

## For whoever opens it

- **The drawings group goes first, and has moved.** It handed off at 9dea0c7ff8, four commits past the 8946bc1f8b43 this branch holds. The difference is not merged here: merge it and run what it reaches again.
- **The licence box in BODY.md is not ticked.** It certifies three points in the name of the person who opens the pull request. It is the only thing the pre-PR check still refuses.
- **#4753 is not closed.** It rolls up a class and the roster holds it open; its last live part, the chart's temperature unit, is cured here.

## Findings

All ten findings are cured and measured with the finders' harnesses at both ends; the table is in BODY.md.

Two things differ from what an issue asked:

- D4-s3-06 asked for `white-space: nowrap` on the receipt's figures. That cuts the costs off a phone. Each figure is held to its unit by a blank that does not break, and the cells give up half their sides on a phone.
- The finder's count for it looks for a plain blank only, so it would read 0 of nothing here. The count in BODY.md reads either kind, on main and here alike: 20 of 96, then 0 of 96.

## The live review

F1 (twice) and F2 to F4 are fixed in this head. F1 came back because the first repair was measured in a fallback font; it is now measured in Roboto, and the check asks for room to spare. The reviewer has not yet confirmed the second repair of F1.

## Since the approved head 4fca91e5d502

- A circuit runs where the pump does (both draws above 0.1 kW together) and its own draw is above 0.05 kW (CHANNEL_ACTIVE_KW), in the slots, the typical power and cost, the tooltip and the shared spans; features_surface holds the number to the constant. One shared mean helper keeps card_clone_copies at its cap.
- Review notes 1 to 3 have checks; note 4: the receipt check asks for 8 px.
- Not taken, each more than a line: note 5 (the replay's cost axis 4 px past the edge from 10 000 a day) needs the axis layout moved; note 6 (the wood caption in a wide fallback font) belongs to the drawings group.
- The plan sensors' forecast rows carry no heat_pump_on, so the card derives it from the two published draws, which is the rule heat_pump_on is made by. docs/dashboard-card.md already states that rule.
- The price view's "solar ahead" threshold is not a circuit's and stays 0.1.
- 013acfd5ac, a later work-in-progress on another ref, is an older trial merge with the drawings, not a descendant of the approved head; it was not used.

## What ran

| on | what |
|---|---|
| 512df56888d5 | entities |
| the same tree, before its commit | the card suite: passes; each of its three new checks red alone on its fault |
| 387337d0b221 (the head less 20 test lines) | the whole browser lane, the drift gate with its claims, features_surface, doc claims, structure, no-copies, arch_score_head, class_ratchet, deployment_shape, comment ratchet, layout, closure selftest, the CI caps of the card counters (16, 3, 0, all at cap), archscore (dS +1.1979 against main, +0.0000 against the approved head) |
| 35a397450c20 (before the shared mean) | features.py: 6453 checks pass; no package Python changes since |
| 4fca91e5d502 and 35a397450c20 | the browser lane on one server with the same fonts: six reds at the approved head, five after, the same five names with the same details. The sixth, the phone receipt check, is green |

The browser lane's five reds there are the P9 grid, the P40 page figures and three process-view checks; they are as on the approved head.

## For the reviewer to judge

- A circuit runs where both draws together are above 0.1 kW and its own is above 0.05 kW. The card derives the first half from the two published draws, because the forecast rows carry no heat_pump_on; that is the rule heat_pump_on is made by.
- The chart has a ground of its own colour over its whole area. In Home Assistant's own themes nothing changes; in a theme whose card colour differs, the area around the three panels now has the panels' colour.
- The pictures in docs/img/card are redrawn except card-plan-chart.png. That one was already out of date on main, its description fits the old view, and a new one has another height.
- The program's own sentences (narrative.py) still print a decimal point. The card shows them only where a line carries no figures of its own. No group owns this.
