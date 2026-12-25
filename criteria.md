# Criteria for part A, written before any measurement of it

Study base: the card batch 465dacbe with parts 2 to 4 of R12-MOVE-M5-CARD-SPLIT merged in.
The verdict is **yes** only if every one of K1 to K7 holds. One miss is a **no**, and the note says which.

| | criterion | holds when | null control |
|---|---|---|---|
| K1 | the build is faithful | the joined file is byte for byte the study base's card, apart from lines the joiner adds, each listed; standard library alone; no import cycle among the modules | one character changed in one module must show in the joined file; a planted cycle must be refused |
| K2 | the browser and the user see no difference | `tests/card.mjs`, `tests/card_browser.mjs` and `tests/card_drift.mjs` read the joined file with the same checks and results as the base; the same elements registered | a joined file with one module left out must fail them |
| K3 | a stale or hand-edited joined file cannot land | the check refuses: a module edited and not built, the joined file edited by hand, a module the manifest does not name, a missing module | the unchanged tree passes |
| K4 | no new merge conflicts | over real pairs of this round's card branches, replayed as module branches, the split tree has no pair in conflict that the single file has not; the joined file never conflicts where the modules merge clean, or a rebuild settles it without a hand | the pairs that conflict today must be found by the replay of today's file |
| K5 | the modules hold their names in | at most 40 % of the top-level names are public, and the names a median function can reach fall by half or more | the same count on the single file: every name reaches every function |
| K6 | a fix opens less | over five real past card fixes, the median of the lines in the opened modules is at most 25 % of the card's, and the median fix opens at most 3 modules | the same five fixes against a split at random boundaries of the same sizes: if that scores as well, the seams mean nothing |
| K7 | the cost is bounded | every existing reader of the card's text runs unchanged on the joined file; the check takes under 10 s; `tools/audit/archscore/score.py --diff` is not worse, with the score's code untouched | |

Reported beside the verdict and not decisive, because each is a proxy or can go either way: time to find an owner, the lines a reviewer sees twice, how a user's stack trace is read back, the re-pinning owed.
