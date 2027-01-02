Fix review: request-changes 5adcbc5fd0599f47608dd18b95fe731cc71ae302
Seat: 538ab200d60b

R13-QUICK-SOLVE e, the delta over 122b46b233. The two losses named last time are cured. An error can still take a part of a search uncounted, and the answer is then called sure. All errors here are planted; I saw none by themselves, and nothing calls a quick solve yet.

## Blocking
1. **Five places in `optimizer.py` swallow an error that `Work.lost` does not see.** `_sure` and the body promise an answer is never sure once an error took a part. My `plants.py`, 8 kinds, 4 asks: 212 hurt runs, 67 called sure, in 14 of those the plan had moved.
   - The polish of a descent (`_lbfgsb_restart`): 48 of 118 sure, 5 moved. Radiators, cooler: score 67.16 for 64.67, coldest room 0.23 K off. The same fault one call earlier, in the descent, reads False.
   - A search with no usable start, if another search follows: 10 of 56 sure, 7 moved; 250 l with stops 80.39 for 79.91. `ranked_starts` raises before its own count, and `_solve_space` and `_solve_space_only` take the error. Without hot water too, before a cap repair (35 l, `space.py`). An error in `_served_space` is lost the same way: 6 of 14 sure.
   - The hot-water re-plan (`_co_optimize`): 8 of 22 sure, 2 moved; two zones with a start price 93.27 for 92.55.
   - The duty-switch pass: 1 of 4 sure, no plan moved. Harmless in these four, as the account says, but it is the same promise.
   Wanted: count in those five excepts, with a check of the polish and of a search that fails whole. `cure.diff`, tried here: sure 67 to 0 in `plants.py`, 3 to 0 in `parts.py`, `guard_pins.py` 1304 pass, all 192 unbroken rows the same. It adds 3 to class_excess_loc and 5 to module_excess_loc, so it has to be paid for. Carry: dismissed: fixed in this group's next head
2. **The count of an unscorable start is pinned by nothing.** With that line of `ranked_starts` deleted, `features_plan.py` (725) and `guard_pins.py` (1304) still pass. Wanted: a check. Carry: dismissed: fixed in this group's next head

## The questions of the brief
- **The three signs left:** the same three at this head (252 hurt, 3 sure), but not only an effect of the harness, as the account says. They are one search that fails whole before or after a good one; the second item above gets there with the real function and its count in place.
- **Mutation proof:** the count of descents deleted, and that of the commit of runs: each fails its named check in `features_plan.py`.
- **Null control:** my 20 asks over 5 kinds: status, sign, drops and plan digest the same on both ends. Rerun at the head: `features_plan.py` 725 and `guard_pins.py` 1304 pass; `structure.py` passes.

## Notes
- Note: the hot-water program (`linprog`) raising falls back to the greedy planner uncounted, by design: 16 of 28 sure, score at most 0.45 worse in those. Say in `Work.lost` that it is left out, or count it. Carry: R13-WHAT-IF-PAGE
- Note: against today's main `tests/closures.json` conflicts, known to the joiner. The scoped gate was not run here and red history was not read. Carry: dismissed: known joiner work
Docs: none: an internal sign that nothing shows yet | none | none
