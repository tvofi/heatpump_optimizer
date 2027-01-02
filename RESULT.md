Fix review: merge 4f22da566f81cd1901e7de5d68f155c06f877bd8

**Condition.** These six have not been seen green by me at this head; each must be, in the fixer's gate or in CI, before the merge:
`tests/guard_pins.py`, `tests/features_surface.py`, `tests/features_model.py`, `tests/entities.py`, `tests/doc_claims.py`, `tests/env_drift.py --all`.
A red one that the base does not have makes this a request for changes.

R13-SEAM-STEP-KERNEL against main 4989674191. The code is the same from 8cf2bee50b on; later commits hold tests and ledger rows.
696222f63b is not the head to merge: F5 was open there.

## Findings, 6, all sent before the freeze (FOUND.tsv)

- F1 blocking, settled at ac0f661fe1: a source with a limit left a colder circuit under what no source gives.
- F2 blocking, a note now: batch time with a limited source, from 1.25 to 1.31 of main's to the figures below.
- F3 note, settled at 295c1df04c: a source of 0 kW gave a step that is not finite.
- F4 blocking, settled at 696222f63b: a test section in the wrong script. The freeze rule's own function returns an empty list at this head; the whole of entities.py is in the condition.
- F5 blocking, settled at 8cf2bee50b (found by the second review, reproduced here): with several circuits the source warmed the tank while a room was short, 137 of 4000 steps, most 3.06 kW (main 780, 11.2 kW). Now 2 of 4000, one circuit, most 0.03 kW.
- F6 note, settled at 8cf2bee50b (second review): a room source moved the last bit between step and batch. 2 of 80 schedules before, 0 of 80 now.

## Run by me at this head, or at 8cf2bee50b with the same code

- 20 valved houses, 30 states, 6 capacities: no circuit under what no source gives, none falling as the capacity rises. Step and batch agree on every buffer temperature. Walks of 8 hours: no floor colder than without the source.
- The equality harness, 76 houses against main: 3 step, 8 batch, 0 held, 9 top, 0 of 4 plans; the limited source moves 24 of 28, at most 0.0066 K colder and 0.0612 K warmer, no heat lost. As BODY.md says.
- Mutation table `--max 0`, no-copies and the structure ratchet pass.
- Time, 40 alternating pairs on one core: batch with a limited source 1.06, 1.15 and 1.20 (one floor, two floors, three groups; control 1.00 to 1.01), single steps 0.97 to 1.00.

## Run by me at earlier heads

- 696222f63b: guard_pins 1262, features_surface 1486, features_model 1227, all pass.
- 1db4ccab46: the ceiling's limits are bit equal to the earlier form in 1920 cases; 0 of 800 steps with a 0 kW source not finite.
- 30d6c30e13: houses without a source have the same plan as main on 12 hour solves, and with 10 kW all but the same.
- 43f5790635: env_drift finds no unclaimed drift and no stale fixture; archscore dS +17.8556, duplication_copies 3 to 0.
- 13 own mutants: 12 killed. One lives and is equivalent: the node a slab circuit reads in `node_draw`, since a floor's law has no bend.
- Finders' harnesses, main to 31f409aaca: #5114 and #5254 and #5454 go to 0 or better; #5159 is unchanged, as the group says.
- entities.py on main fails 2 checks on my machine (coverage cache, release ZIP); they are not the branch's.

## Notes

Note: BODY.md names 696222f63b as the head. It needs this head, the order of the source (F5), the room source (F6) and the batch figures above.
Note: a batch with a limited source costs 6 to 20 % more than on main. Over the 5 % asked for, and only in houses with such a source: each circuit's own heat is a second delivery. BODY.md states it.
Note: with a 1 kW source a whole solve took 1.65 of main's time on two floors, most of it a longer search (411 batches against 261), measured at 30d6c30e13. Carried to R13-SEAM-SPEED.
Note: the slab in series has two owners, one for arrays and one for numbers, because of an import cycle; entities.py holds the list.

No documentation is owed: docs/configuration.md does not describe the split. VERSION, manifest and release notes are untouched; the branch merged cleanly with main at 33fe6194ce.
