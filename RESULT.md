Fix done: 7b30ad8f5a424a5f3e728c1adf6ca093542adf14

The repair after the final review (request-changes at 9bcb92555c). No production line changed: `tests/features_surface.py`, `tests/work_budgets.json` and two docstrings in `dev/audit/harnesses/r13_slow_houses.py`.

## The check
- `sub_steps` and `sub_step_rows` stay exact. `calls` is read to within 16, one rule for every row.
- Measured over 51 starts a last bit apart, tank and wood tank: sub-steps and rows never move, `calls` moves in the houses with two tanks, at most 7 from the record. One call more in each run of steps adds 24 to 192 in a kind; one in each sub-step 192 or more. A walk that asks in each sub-step differs by 43 or more.
- AMD Milan without AVX-512 and AMD Genoa: the section is red at head 9bcb92555c on Milan at all of k = -3..3 and on Genoa at all but k = 0; with the change green at all seven on both; red at k = -3, 0, 3 with either added call.
- The whole of `features_surface.py`: 1495 of 1495 on Milan and on Genoa at 7b30ad8f5a.
- The budget gate: 16 of the reviewer's 18 plants refused or passed as named; the other two are the ones free by design (`us_per_sub_step`, the seconds of a new kind). The other 11 budget files are judged as before (1399 moves).

## The replayed day
At 9bcb92555c it read 4,379,683 against the limit 4,370,420, so `tests/replay.py` was red: merging #5254 made the one-zone step without a valve call `_held_list` (9,263 calls, no other function moved). Not rounding: the same count on both processors, and at seven starts a last bit apart (k = 0..3 on one, 0..-3 on the other). The limit is now 4,379,683 and stays exact, as the orchestrator ruled: the file is new in this branch.

## Also run at 7b30ad8f5a, Genoa
entities 3536/3536, structure, no-copies, doc_claims 493/493, guard_pins 1281/1281, `mutation_table.py --scope changed --max 0` (no production line changed here), and prepr with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`: rc 0, against main 054dccdb97.

## For the orchestrator
**The head does not merge with main 4a56951fdb (#5800):** a conflict in `tests/features_surface.py`, there at 9bcb92555c too. prepr against today's main stops on it, so it was run against 054dccdb97. No merge was made here.

## Not run
`tests/stress.py`, `env_drift`, `tests/replay.py` as a whole (its counted arm was run alone), the architecture score. The `cycle_calls.py` row of the body is from before #5254's join, and says so.
