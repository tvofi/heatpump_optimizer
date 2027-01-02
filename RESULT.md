Fix done: step 2 8ea3c509b6690bc321d37404da2448ac7ba0125a

R13-CARD-HOUSE, step 2 (one grid), on refs/heads/handoff-wip/r13-card-house. It holds main at 8cc5845e0bf, with the card's helpers and drawings; merge-tree with main at 307d9a2dff is clean. BODY-step2.md and TITLE-step2.txt are ready for the pull request.

## For whoever opens it

- The licence box in the body is not ticked: it certifies three points in the name of the person who opens the pull request. It is the only thing the scoped pre-PR check refuses.
- No budget is raised. tests/ci_budgets.json and tests/structure_budgets.json are as on main.

## The finders' harnesses

| issue | before step 2 | here |
|---|---|---|
| #5284 rows out of the page; non-admin overflow | 12; 565 px | 0; 0 px |
| #5285 lowest control; violations with a finger | 21 px; 4 | 24 px; 0 |
| #5286 cells that scroll the whole page | 17 | 0 |
| #5287 languages that overflow; widest | 6; 97 px | 0; 0 px |
| #5290 bars off their start | 36 of 36 | 0 of 36 |
| #5293 away field against time field, light and dark | 3 and 4 | 0 and 0 |
| #5306 scenario notice against wood notice | 4 | 0 |

Run at df918d44bd, before the last merge of main. For #5286 the whole harness read 0 at 570414e2b5. Main has since removed the setup assistant, and the harness stops when it looks for that table, after 0 in every savings row at 375 px.

## What ran at the head

tests/card.mjs, tests/card_browser.mjs with the pictures redrawn (no change), card_drift against 8cc5845e0bf, structure, doc_claims (493), features_surface (1406), closure no-copies, archscore (dS +0.0000 against 8cc5845e0bf), ci_predict and the merged structure inside the scoped pre-PR check: all pass.

tests/entities.py is still running at the head. At df918d44bd it had one red, the release ZIP check, whose build step fails; the server has no zip program, which is the likely cause.

## Limits

- The editor: at 480 px every box is in reach again. At 320 px the third column is out of reach.
- The comparison of twelve houses before and after was made before the drawings group was merged in.
- Not built: a reason of its own for a disinfection release (the optimizer's size caps have no room); the iPhone download, untried on a phone; the combi store drawn as one tank (step 7).
- Two suspicions, not checked here: a what-if time field may lose focus during a plan update; `_resolve` may take another pump's sensor when nothing is configured and the home's own renamed sensor is unavailable at page load.
