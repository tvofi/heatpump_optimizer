Fix done: 1e42f8dc956bf58cf39e480305227a9adaa75676

R13-HONEST-SAVING on refs/heads/handoff-wip/r13-honest-saving, base main 33fe6194ce. BODY.md and TITLE.txt are ready for the pull request. All three findings (#5260, #5490, #5492) and the carries of both design reviews are built.

## For whoever opens it

- **R13-CARD-HELPERS and R13-CARD-DRAWINGS go first.** The branch holds the helpers at 4fca91e5d5, its newest head when the card part was built.
- **The licence box in BODY.md is not ticked.** It certifies three points in the name of the person who opens the pull request. It is the only thing the pre-PR check refuses without.
- **Main has moved since, to 4a56951fdb, and one file conflicts: `tests/features_surface.py`**, where both sides add a section at the end. Keep both, this group's and main's. The rest merges by itself; the ratchet driver gives `module_excess_loc` 16617, to be checked with `tests/structure.py`. The head is frozen, so it is not merged here.
- The card helpers have moved to 35a397450c. That merges without a conflict; the card suite has not run on the two together.
- The edit of coordinator.py is the last commit, alone with its test.
- One text check has one unit of room left: D6 s8 holds 4499 of 4500. Another sentence in its files goes over, also one that comes with a merge.

## The live reviews

- **Warmer rooms, both findings: closed.** One rule now bounds cooler and warmer rooms: the energy spared or spent beyond the thermostat's, heat kept included. The summer month reads 0.00 and 68.45. A pump equal to the thermostat reads 0.00 in every part in 50 houses, with the rooms' own comfort money left in. I did not rerun the second reader's spring house itself: its script is not on the ref.
- **The cost of that rule:** in all ten golden houses with warmer rooms the line reads 0, because none bought more than the thermostat. The line now shows only where a house did.
- The scenario note stands under its own table again. The docs say that an open month scales the heat kept.
- Named in BODY.md and not changed: the two faults of main's total, the open month's scaling, three wrong-clock cases, "More electricity" in a house that is warming up, and the recorder's size limit in the largest house.

## What ran

| on | what |
|---|---|
| this head | entities, features, surface, model, cycle, finite_boundary, guard_pins, doc_claims, card, class_ratchet, typing_ruler, validate, structure; `mutation_table.py --max 0`; the scoped pre-PR check; the finders' scripts; archscore |
| e1557ff729, one code comment and five pins earlier | the whole browser lane, card_drift, harness_headers, no-copies, md_tables, features_plan |
| 1ff7d8250f, before the scenario note moved | `env_drift.py --all`, the house matrix |
| 13a949ad93, before the one-rule bound | the other scoped scripts, all green |

**No verdict here:** `tests/arch_score.py`. It ran into my 50-minute limit on a busy box and was not run again; the lead's servers run the whole suite. `stress.py` is left to CI. The server result was not on its ref when this was written.

## For the lead to judge

- "Cheaper hours" has no second word below zero, as the other parts have. The design does not ask for one, so none is built.
- Two golden fixtures carry `cost_per_month` as 30.4 times their recorded cost per day. A whole record on the canonical machine replaces them.
- The electric heater's own line goes to R13-BACKUP-HEATER, as the design says.

`previews/` holds the page in five houses, light and dark, desktop and phone, one of them below zero. On a 375 px phone the months table is 3 to 8 px too wide, as the design found it on main; the new table fits.
