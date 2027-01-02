Fix review: request-changes 122b46b233708db28ce200bb08a9b6e0fd4799f4

R13-QUICK-SOLVE, the delta over c01280a396. Both earlier points are cured as they were written; one way to a wrong sure sign is left.

## Blocking
1. **A quick solve that loses one of its two starts to an error is still called sure, asked or not.** `lockstep.scored_outcomes` leaves the broken descent out, `_multi_start_minimize` goes on with the other, the status is "optimal" and nothing counts as dropped; with one end left the sign "two descents apart" cannot speak either. My `parts.py`, 7 kinds, 3 asks: one descent broken in 46 runs, `sure` True in 35. Nothing asked, two zones: 70.6 kWh for 68.5; radiators without hot water: 40.5 for 38.9. Asked, much cooler, radiators and 200 l: 30.7 for 29.5. The same where the commit of runs breaks (`_commit_runs`, its except): 2 of 3. A start the budget takes reads False, so the same loss gets two answers, and the help on `_sure` and the body promise "never one that dropped a part". The errors are planted; I saw none by themselves, and nothing calls a quick solve yet.
   Wanted: count what an error took and read it in `_sure`, with a check of both. `cure.diff`, tried here: `Work.lost`, two places that count, one that reads, one field in a stand-in of `guard_pins.py`. Wrong signs 40 to 3; the 3 left replace the whole search function and so its count. Every unbroken answer and sign is the same, and all 1304 guard pins pass. Carry: dismissed: fixed in this group's next head

## The questions of the brief
- **Earlier blocking 1, cured.** Every descent broken: 21 of 21 read False. Budgets from 2 % to twice what the solve spends: 138 runs dropped something, all False; no budget moved a plan without a drop being counted. With the old order of the sign put back, `guard_pins.py` fails on the named check.
- **Earlier blocking 2, cured.** Both places in `strings.json` and in da, de, en, fi, nb, sv say: up to three extra solves for the power-cap tile, none for a degree tile. The code does that: a degree tile runs the thermostat's side alone (`whatif.reference_cost`), the cap tile one solve and at most a pair. `docs/configuration.md`, `docs/how-it-works.md` and `const.py` agree.
- **For the joiner:** keep `_sure(..., inputs.asked)` with its failed and dropped test (and the lost one), the two new sentences of `price_tiles_enabled` in all seven files on top of the chain's text, both sides' guard pins, `plan_in_hand.py` in the closures, and re-record the work budgets; at fefa0e21ea exactly those files conflict.

## Notes
- Note: two searches in one solve: where only the later one breaks (the hot-water re-plan), the first plan ships as "optimal" and can be sure. The cure covers it, as each descent counts. Carry: dismissed: part of the blocking point
- Note: the tile without its empty coldest room is read by nothing: the card reads that name from a what-if answer only. Carry: dismissed: checked, no effect

## Checks at this head, all run by me, each exit code 0
`entities.py` ALL 3536 ENTITY CHECKS PASSED; `features.py` ALL 6452 FEATURE CHECKS PASSED; `features_plan.py` ALL 723; `doc_claims.py` ALL 493; `structure.py` RATCHET PASSED. Golden drift against c01280a396: 57 scenarios, none moved. VERSION, manifest, notes and claims untouched. The scoped gate was not run: it is owed before the word merge, at the next head.
Docs: a degree tile costs no solve | degree tile, price tile, extra solve, min_room_temperature | none
Next round: the one point and its delta only.
