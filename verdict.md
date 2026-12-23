Fix review: merge d256b6c3e7f5adc89dab4e02d114703cee8fd8e4
pending-ci: gate

Round 4 of #4867, a delta review of the two commits on 839de51dda98 (`ev/delta.diff`): `processCopTile` in the card and three new checks in `tests/card.mjs`. Both items of the block on `probe/pre-4867-839de51d-local` are resolved. No reason was found to widen the review.

## Prior block items

1. **False reason for a missing COP: resolved.** The last reviewer's grid, 1440 states, finds no contradiction here; run again on 839de51dda98 it still finds 40, 18 and 4 (`ev/grid_head.txt`, `ev/grid_prev.txt`). A second grid of mine covers what that one does not: heat of 0.04 and -0.04 kW, a negative COP, the duty sensor, supply and return temperatures, hot-water charging, and four plants. Over 31104 states it finds none here, against 2136 and 2400 on 839de51dda98 (`ev/grid2_head.txt`, `ev/grid2_prev.txt`). Where no true word exists the tile is left out, which the block allowed.
2. **Three cooling lines with no check: resolved.** Each of the three mutants now turns exactly one check red: `&& !dhw` the hot-water charging check, the other two the signed-meter check (`ev/mutants.txt`). The second check asserts the flow's provenance, as asked.

## Mutation proof

Each mutant alone on the card, with the process view block of `tests/card.mjs`. Unmutated control: 74 of 74. The card of 839de51dda98, and the two guards the repair adds to the choice of reason, each turn the 720-state check red.

## Notes

- Note: test-gap: dropping `&& why` from the last line of `processCopTile` turns no check red. I judged it not blocking: the mutant draws "COP now —" with no caption where the head draws no tile (`ev/survivor_drawn.txt`), so it says nothing false. The body's statement that the tile is left out is true at this head but not held by a check; asserting a null tile for a COP sensor at 0 beside 7.4 kW would hold it. Carry: dismissed: the mutant draws no false statement
- Note: evidence-drift: 20 of the 504 renders differ by hash from the committed `manifest.json`, all in cell M27 state S14, with every measured field equal. The body says this and that they already differed at 839de51dda98; I did not render that head. Carry: dismissed: only the picture hash differs, no measurement
- Note: stale-body: the live pull request body still describes 839de51dda98. The new text is on `handoff-body/r12-fix-4867` and names this head. Carry: dismissed: set when the head is pushed

## Evidence

- RESULT cop_grid cells=1440 head=0 prev=40+18+4
- RESULT cop_grid2 cells=31104 head=0 prev=2136+2400
- RESULT mutants=7 killed=6 survivors=1 control=74/74 (the previous card counts as one of the seven)
- RESULT `tests/card.mjs` in full: all passed. `tests/card_browser.mjs` in full with the matrix: all passed, 504 renders, no text overlap, straddle or non-orthogonal pipe. Two were read at full size (`ev/`); neither shows the changed COP state, which the matrix does not hold.
- RESULT `card_drift.mjs` against merge base 733cc7fc7f6e: 49 states moved and claimed, 1 identical.
- RESULT `git merge-tree` against main d92805c868dc: exit 0, both claim files `MERGE-CLAIM: resolved`. `closure.py no-copies` passes. `VERSION`, the manifest version, the release notes and the budgets are untouched.
- Built by this reviewer, not the finder: `ev/reviewer_grid2.mjs` and `ev/reviewer_mutants.py`. The published first grid did not parse, because its legacy path string had been scrubbed; I restored that one line.
- Not run, left to CI: the gate, `tests/entities.py`, `tests/features_surface.py`, `env_drift.py`. The delta moves no Python file. The pull request's own checks at 839de51dda98 were mostly cancelled, so they show nothing about this head.
