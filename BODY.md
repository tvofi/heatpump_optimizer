R11-SEAM-store-cells, part 4 of the approved design (design/R11-SEAM-store-cells at e6977c1f00, Design review: approve at a8486c7799): manual_plan. The design's rule (section 2) sorts the plan as a user command, executed as given or not at all, so its fields take `whole=` and no loader is edited. `ManualOverride.from_dict` raises `ManualPlanError` on a bad expiry or slot, and `_async_load_manual_plan` then saves `{}`: one unreadable field discards the plan whole.

- `custom_components/heatpump_optimizer/store.py`: a reason constant `_COMMAND`, given as `whole=` to `space_slots`, `dhw_slots`, each channel's `slots/#/start` and `slots/#/end`, and `expires_at`. `created_at` stays cell-only: `from_dict` reads an unparseable one as `None` and keeps the plan.
- `tests/finite_boundary.py`: the four `manual_plan:` entries of `_A6_CELL_SPENT` are deleted.

Carry 0 (the 86 cell-only entries of `_A6_CELL_SPENT`, from #3714 item 8b287256): open, part 4 of the design's eight. This part removes the four manual_plan entries; the remaining parts are the approved design's own (section 7: 7, 5, 6 and the draws half of 3, then 1, 2 and the rest of 3), each re-measuring `RESULT domain_cell_spent` at its own merge base, and the carry stays pending until the last part. This part produces no finding beyond them.

Alternative: `whole=` on the four measured labels only. Lost: `dhw_slots/#/*` and the `space_slots` channel key go through the same `parse_channel` (a bad dhw row or a non-list channel raises, probe below); declaring one channel and not its twin would leave a declaration the loader contradicts the day the seed gains a dhw slot.

## Head

70f8a4579ad75b084daa3bd1b2205c2f7298680b, measured on merge base 6c57eb2ee620db3000a8732ba3af5a8645a89745 (origin/main 6c57eb2ee6 at 2026-12-04T04:30Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 6c57eb2ee6...HEAD --mutant 'custom_components/heatpump_optimizer/store.py:<L> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py'`, one per line `--list` draws as `LINE_REVERT`:

- `PROOF custom_components/heatpump_optimizer/store.py:619 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:620 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:621 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`

The design owes no mutation for this part (section 6: "`whole=` only, no loader edit, no mutation owed"); the three are the declaration's own revert. The `_COMMAND` assignment's `STMT_DEL` is a `NameError` at import. The diff adds no other `.py` line outside `tests/`.

## Null control

- Each field given `whole=` keeps its measured cost: the head's `COST manual_plan:dhw_slots 4`, `COST manual_plan:expires_at 4`, `COST manual_plan:space_slots/#/end 4`, `COST manual_plan:space_slots/#/start 4` (`PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`, `  COST` lines) each equal the figure of the removed entry (4 each at the base).
- The fields the seed does not probe (`dhw_slots/#/start`, `dhw_slots/#/end`, `space_slots`), by a scratch probe on `ManualOverride.from_dict` with the stub on the path: the in-domain plan (one dhw slot) is kept; a dhw slot `start` or `end` of `"x"` discards it; `space_slots` of `{"a": 1}`, `"x"` or `7` discards it.
- The healthy rich seed round-trips unchanged through every loader and saver (the check "the healthy rich seed round-trips unchanged ... (null control)", ok at the head).

## Figures

From `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` (Arm 6), at the merge base and at the head:

- `RESULT domain_cell_spent`: 86 at the base, 82 at the head; the fall is the four deleted entries.
- `RESULT domain_cell_refused`: 0 and 0. `RESULT domain_whole_unused`: 0 and 0. `RESULT domain_refused`: 0 and 0.
- `RESULT domain_whole_fields`: 78 and 82; `RESULT domain_cell_fields`: 208 and 204 (the four labels moved from the cell sweep to the whole sweep).
- `ALL 127 FINITE BOUNDARY CHECKS PASSED` at the head.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tools/audit/archscore/score.py --diff 6c57eb2ee620db3000a8732ba3af5a8645a89745`: `Architecture score: dS +0.0000 NULL`.
- Scope, `python3 tests/closure.py select --diff 6c57eb2ee6`: `MODE: SCOPED -- 27 script(s) run, 11 scoped out.` All 27 green with `PYTHONPATH=tests/hastub`: 11 under `GATE_SCOPE=auto ./tests/run.sh` before its 30-minute background limit stopped it in `tests/entities.py`, the remaining 15 run directly (`GOLDEN_MODE=drift GOLDEN_REF=6c57eb2ee6`; `tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s)`). Neither claim file is touched.

## Red checks

none

## Forward-carry

none

## Friction

none
