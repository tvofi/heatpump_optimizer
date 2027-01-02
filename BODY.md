The structure rows, the score and five smaller checks counted something other than they say. This makes each read what it claims, deletes the dead members the honest census names, and lowers the records that had gone slack. Two rows that rose with the count are paid in the code, three are raised as corrections. It changes no value a plan, an entity or a store holds.

- The entry's keys have one owner, `entry_config.ENTRY_KEYS`. The factory reset and the debug download each walked `const.py` for them.
- The coordinator holds what the last solve left in `_plan_hub`, beside the pipeline that writes it. Reading the plan no longer reaches through every read of the solve.

Closes #5217
Closes #5351
Closes #5440
Closes #5443
Closes #5444
Closes #5445
Closes #5446
Closes #5447
Closes #5448
Closes #5449
Closes #5450
Closes #5451
Closes #5453
Closes #5455
Closes #5458
Closes #5459
Closes #5507

Refs #4677: its parts D7-k1-28 and D7-k1-29 were in the tree already, D7-k1-17 is settled here. The committed rosters list it under a round-12 group.

Refs #4733: a roll-up of 19 issues, which stays open while a member is open.

## Head

12be81e8de5e17fe6ab025624e42e45fd8c101b4

It holds main at 4a56951fdb, with the joined repairs at 4c865d50d1. The suites ran at 6fbe6430bf; what came after is main's documents and tools, one mutation pin and recorded closures. `tests/entities.py`, `tests/structure.py`, `tests/doc_claims.py`, `tests/features_plan.py` and the closure checks ran at the head.

## Mutation proof

Each corrected rule of `tests/structure.py` was reverted or removed in a copy, and `r12_counter_self_check` was read: 20 of 20 mutants turn a check red, the unmutated file turns none. The one the review found alive, a module imported inside a function and read by a def nested in it, now turns "a module a function imports is read by the defs nested in it" red, 1 of 1. For the instruments beside it the finder's own plants are the proof:

- cycle lane: its `payload2x` arm fails in 5 of 5 scenarios, 0 of 5 before; the clean arm passes 30 of 30.
- class ratchet: a planted P1 and a planted P7 seam are refused, 2 of 2, both accepted before.
- slider grid: minimum 16.05 on `wi-temp` and 0.605 on `wi-quiet-frac` fail `tests/card.mjs`; both passed before.
- payload readers: a planted unproduced read in a new module is refused; accepted before.

The added production lines:

- `mutation_table.py --scope changed --pin-killed` finds one site in them, the guard of `_note_solve_failure`, and `tests/features_cycle.py` kills it; it is pinned in place of the line it replaces.
- By hand, 4 of 4 turn checks red: the debug download given no keys, and `ENTRY_KEYS` left empty (`tests/debug_collect.py`, "the replay half carries the entry's inputs"); the pipeline given no buffer, and one buffer for every coordinator (`tests/features_cycle.py`, "the life table" among others).
- What a factory reset keeps is the same 108 keys with the same reasons at both ends, and `ENTRY_KEYS` the same 314.

## Null control

- Stored data, diagnostics and plans are equal to the byte. `tools/replay/dbg_bundle_gen.py --days 2` with a restart, at 4c865d50d1 and at this head: every store document, the cycle rows, the published payloads, the issued forecasts and the trace. Only readings of time and memory differ, in the same places as between two runs of 4c865d50d1.
- `tests/env_drift.py --all` against 4c865d50d1: no drift in 57 scenarios, both claim files unchanged. They cover one and two zones, tanks, valve modes and houses without hot water.
- The score's calibration (planted cases, red team, 45 stored commits): 666 checks pass, and `expected.json` and the weights are byte-identical. The 45 stored commits keep the old counters' readings, so that they hold says nothing of the new ones; the review measured the 5 newest pairs anew, and no verdict changes.
- Each new self-check holds its control: what must not be counted beside what must.

## Figures

| row | at the round-12 end, old counter | corrected, same tree | corrected, 4c865d50d1 | this head |
|---|---|---|---|---|
| `const_modules_over_50` | 4 | 5 | 5 | 4 |
| `coordinator_module_reach` | 9 | 16 | 16 | 16 |
| `coordinator_multiassigned_attrs` | 70 | 74 | 74 | 74 |
| `seam_cut_total` | 306 | 411 | 410 | 300 |
| `archscore.coordinator_private_reach` | 2 | 18 | 18 | 18 |
| `archscore.literal_clone_copies` | 97 | 90 | 90 | 90 |
| `name_kept_members` | 33 | 13 | 13 | 9 |
| `unread_members` (new) | none | 11 | 11 | 7 |
| `foreign_private_reach` (new) | none | 37 | 37 | 37 |

Round-12 end is 9b111749ab. Commands: `python3 tests/structure.py`; `python3 tools/audit/archscore/vector.py .`, each run on that tree with the old and with this head's instruments.

`python3 tools/audit/enumerate.py` reads the entity keys from the new owner: 71 keys at the base and at this head, the same list.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 4c865d50d1`: dS +1.0000, `dead_members` 1 to 0, both trees read with the corrected counters. It is the deletion of `learning_freeze.space_evidence`; the old counter read 0 at both ends. No other term moves.

## Class ratchet at a merge

Two pull requests that each close a seam of one class merge as text and leave the class record one high. `tests/class_ratchet.py` then names the class and the count to set; the joint test of a batch stops it before main.

## Raise justification

Three rows are raised, each a correction of the count at an unchanged tree: the corrected counter reads the same at 9b111749ab, where round 12 ended. Under the owner's mandate 8291310856.

- `coordinator_module_reach` 9 to 16: ten private reads in `CoordinatorDiagnostics` and two writes of `_ctx` at weight three.
- `coordinator_multiassigned_attrs` 70 to 74: `_energy_totals`, `_external_heat`, `_sysid` and `_thermal_model` are changed in place by a second function.
- `archscore.coordinator_private_reach` 2 to 18: sixteen reads of public views of a private member, each counted as the read it resolves to.

Payments tried: two are taken, so two rows are not raised. (1) One owner for the entry's keys, `ENTRY_KEYS`: `const_modules_over_50` stays at 4, the debugger reads 6 names of `const` in place of all; dS 0. (2) The plan's write buffer beside the pipeline, `_plan_hub`: `seam_cut_total` is 300, under its record of 305; dS 0. Its one line and one statement come back from two locals of the plan narrative, each read once. Not taken: (3) a narrower counter, which is the fault this removes; (4) a public snapshot for `CoordinatorDiagnostics`, which pays `coordinator_module_reach` 16 to 6, since the two `_ctx` writes stay, and is a move of its own; (5) moving the four attributes' second writers, which is the later group R13-SEAM-FEEDS's move; (6) hiding the public views again, or spelling a view with the private name inside its path, which takes the sixteen reads out of sight and not out of the code.

Before and after, read with this head's corrected counters, the score moves by +1.0000, the deleted function alone; each of the two payments moves it by 0. The gate reads with the base's own scorer, whose old counter saw 0 dead members at both ends:

Architecture score: dS +0.0000 NULL

## Red checks

- `budget-raise-gate`: red until the three raises above are approved at the head, as it is made to be. The cheaper detector is `tests/structure.py`, which every push runs and which named them; no other exists.

## Forward-carry

- `_slab_fit_used` is read by tests alone and stays in `unread_members`; that group deletes it (`dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json` on `plan/r13`). Carry: R13-SYSID-ONE-FIT
- Predictions for the three corrected score measures are to be read again from the corrected end values before the first refactoring (the same roster file). Carry: R13-ONE-FACT-ONE-OWNER
- A view spelled `_view("_ctx._thermal_params")` takes `archscore.coordinator_private_reach` from 18 to 10 with no code improved. The old counter saw no view at all, so it is no step back. Counting a path whose last name is private closes it (the same roster file). Carry: R13-ONE-FACT-ONE-OWNER
- Some 25 to 30 of the 411 were names that are no coordinator state (prices, series, timestamp, outdoor_temps, humidity, channel_pins). `_plan_hub` takes away their spread to five seams; the imprecision of the escape analysis itself stays (the same roster file). Carry: R13-SEAM-LIFECYCLE

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
