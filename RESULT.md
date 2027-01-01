Fix done: 4fca91e5d5025e455d6a15dc4378147d3332b0b3

R13-CARD-HELPERS on refs/heads/handoff-wip/r13-card-helpers, base main 4989674191b5. BODY.md and TITLE.txt are ready for the pull request.

## For whoever opens it

- **The drawings group goes first.** It had not handed off by 23:05 UTC: refs/heads/handoff-wip/r13-card-drawings does not exist, only its -wip twin. This branch holds that twin at 8946bc1f8b43, its newest commit. If the group hands off anything else, merge the difference and run what it reaches again.
- **The licence box in BODY.md is not ticked.** It certifies three points in the name of the person who opens the pull request. It is the only thing the pre-PR check still refuses.
- **#4753 is not closed.** It rolls up a class and the roster holds it open; its last live part, the chart's temperature unit, is cured here.

## Findings

All ten findings are cured and measured with the finders' harnesses at both ends; the table is in BODY.md.

Two things differ from what an issue asked:

- D4-s3-06 asked for `white-space: nowrap` on the receipt's figures. That cuts the costs off a phone. Each figure is held to its unit by a blank that does not break, and the cells give up half their sides on a phone.
- The finder's count for it looks for a plain blank only, so it would read 0 of nothing here. The count in BODY.md reads either kind, on main and here alike: 20 of 96, then 0 of 96.

## The live review

F1 (twice) and F2 to F4 are fixed in this head. F1 came back because the first repair was measured in a fallback font; it is now measured in Roboto, and the check asks for room to spare. The reviewer has not yet confirmed the second repair of F1.

## What ran

| on | what |
|---|---|
| this head | the card suite, the drift gate with its claims, the whole browser lane, entities, surface, structure, doc claims, comment ratchet, no-copies, the finders' harnesses, archscore (dS +1.1979), the scoped pre-PR check |
| cb0439cce228, an earlier state of this branch | tests/features.py. What changed since is the card, its tests and one cap |
| 013acfd5ac, before the review's fixes | the whole scoped gate: 14 scripts, one red, doc claims, over the size of a picture that is back to main's |

The mutation pins have nothing to pin: no Python line of the package changes. Closures were not recorded here; the closures job does it.

## For the reviewer to judge

- The card now calls a step running above 0.1 kW for each circuit, as the arbiter does. The program also has 0.05 kW for one circuit's share of a running step (CHANNEL_ACTIVE_KW), which grades a step's reason and not whether it runs.
- The chart has a ground of its own colour over its whole area. In Home Assistant's own themes nothing changes; in a theme whose card colour differs, the area around the three panels now has the panels' colour.
- The pictures in docs/img/card are redrawn except card-plan-chart.png. That one was already out of date on main, its description fits the old view, and a new one has another height.
- The program's own sentences (narrative.py) still print a decimal point. The card shows them only where a line carries no figures of its own. No group owns this.
