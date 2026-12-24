# The architecture score: what the study decided

**Keep the score as it is, and repair how it counts.** We tried three new sets of prices. None did better than today's on bug fixes that had been held back from the people who proposed them.

## What changes

1. **Three ways to cheat are closed.** Today someone can gain about 11 points, half a round's target, by adding type labels to copied code without removing a single copy. The repair first proposed for two of the three could be passed by writing the same trick slightly differently, so I ordered a wider one.
2. **One fault is no longer charged twice.** A public function that nobody uses counted under two headings. It now costs once. Adding one is still refused.

## What stays

- **All other prices.** That includes the high price on copied code. The study could not show that copies cause bugs. It never measured the other reason to remove them: keeping them in step costs work. So the price stays until that has been measured.
- **The rule that the central coordinator may not grow without a stated reason.** Without it, removing one copied function would have paid for almost 2,000 new lines of logic there.

## Your point about refactoring

- All seven parts of the planned clean-up of copied code earn exactly what they did before.
- Splitting up the solve step still earns very little, 0.16 points, although it is sound work. Every price we tried that pays it more also pays the cheats more.
- The planner may plan work that scores nothing, if it says why the work is worth doing.

## What we do not know

- Whether a better score means fewer bugs. Code that is handed the coordinator did get more fixes in the data we studied, but the held-back data did not confirm it.
- Whether 8.93 is the right price for copies. Nothing supports the exact number.

At the end of round 12, seven of the 24 measures are read again with the new fixes, and we count how often one copy is changed and the other forgotten.

## What I need from you

1. **Your approval on the pull request** that makes the two changes, once it is ready.
2. **From round 13, a target of 22.2 instead of 22.7.** It is the same 30 % improvement, with one measure fewer in the sum. Round 12 keeps 22.7.

One warning: by my rough sum, round 12's merged and planned work reaches about 17.6 of the 22.7 points, most of it from removing copies. The planner should tell you how it means to close that gap, or that it will not.
