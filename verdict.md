Fix review: blocked 839de51dda98db4e11e1cb7cbe9beda43af40586 wrong-caption: the two blocking findings of the last review are not repaired at this head: the COP tile still says "no heat right now" or "idle" beside a positive Heat output, and three cooling lines still have no check

Round 3 of #4867, a delta review: `git diff ea1c5325 839de51d` and the findings of the block at ea1c5325e21dffadca1f80ff5b648130a806c64d (`probe/pre-4867-ea1c5325`). The delta is one line, the regular expression of the `cssRule` helper in `tests/card.mjs` (`ev/delta.diff`). It answers the code-scanning alert and nothing else.

pending-ci: gate. The cloud test at this head had not finished when read.

## Block

1. **`processCopTile` gives a false reason for a missing COP.** Not repaired. The card is the same file as at ea1c5325, blob 60f051468ebe (`ev/card_blob.txt`). I ran the last review's state grid again at this head (`ev/grid_head.txt`): of 1440 combinations, 40 say "no heat right now" beside a positive Heat output, 18 say "idle" beside one, and 4 say "no heat right now" with the pump's state unknown. The same counts as before. One example: a COP sensor that reads 0 with a flow meter gives "Heat output 15.1 kW calculated" and "COP — no heat right now".
   To clear it: say "no heat right now" only when the heat figure is known and not above zero, and "idle" only when no positive heat is shown; otherwise leave the tile out or use a true word. Add the COP sensor at 0 to the "process view COP" check. Carry: R12-OWNER-PROCESS-FLOW-OVERHAUL
2. **Three cooling lines can be removed with no check going red.** Not repaired: the delta adds no check. They are `&& !dhw` and `|| (coolingMode && (heat || 0) < 0)` in `processRunState`, and `Math.abs(meterQ)` in `processFlows`. The last review showed what each one draws wrongly when it is gone. I did not run those three mutants again, since neither the card nor any check changed.
   To clear it: two states in the "process view cooling" block, hot-water charging in a cooling mode, and a signed heat meter as the only reading with the flow's provenance asserted. Carry: R12-OWNER-PROCESS-FLOW-OVERHAUL

The body does not mention either finding.

## Prior notes

- Code-scanning alert 86: resolved in the text. `cssRule` now escapes the backslash as well as the dot, and the body answers the alert. For the selectors in use, which hold dots only, the pattern is the same as before. Whether the alert closes is CodeQL's to say. Carry: dismissed: repaired at this head

## Evidence

- RESULT grid at this head: cells=1440 no_heat_beside_heat=40 idle_beside_heat=18 no_heat_unknown=4. The instrument is the last reviewer's.
- RESULT `git merge-tree --write-tree` against main ed93672c0413: exit 0; both claim files print `MERGE-CLAIM: resolved`.
- Carried from ea1c5325, since no production line has moved: the visual check over 504 renders, the 14 findings of the visual review, the mutation proof, `card_drift` and `env_drift`.
- Not run: `tests/card.mjs` in full, `tests/card_browser.mjs`, `tests/features_surface.py`, `tests/entities.py`, the gate.
