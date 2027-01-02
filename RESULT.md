Fix review: merge b8605d7d6be0526e8ef2f838e3b059851d4350f4
merge once the rows are recorded: three raised, two better paid (below). The raise or payment commit comes back to me as a delta.
Docs: none owed.

## The five rows
Read with the old and the new counters at 9b111749ab and at main 33fe6194ce, and with the new ones at the head. Old: 4 / 9 / 70 / 306 / 2 at both trees. New: 5 / 16 / 74 / 411 / 18 at both trees and at the head. So every rise is a correction at an unchanged tree.

1. const_modules_over_50, 5: count right. debugger.py hands all of const on. **PAY, keep 4.** entry_config.py already walks `vars(const)` by the same rule for FACTORY_KEPT. One owner there, `ENTRY_KEYS = replay_doc.conf_keys(vars(const))`, used by FACTORY_KEPT and passed by the debugger. Tried: row 4, debugger at 6 names, ENTRY_KEYS equal to today's 314 keys, FACTORY_KEPT identical (108), score unchanged. The body's payment (3) priced 315 names and missed this.
2. coordinator_module_reach, 16: count right, no doubles: 10 private reads in CoordinatorDiagnostics, and 2 writes of `_ctx` at weight 3. All 8 pairs seen at run time are now listed (5 were not). **RAISE to 16.** No small payment improves the code; no plan group owns it.
3. coordinator_multiassigned_attrs, 74: the four new names are right (_energy_totals, _external_heat, _sysid, _thermal_model). **RAISE to 74.** Later owner: R13-SEAM-FEEDS, whose move prices this term.
4. seam_cut_total, 411: a right correction: with the views spelled as direct reads the old counter says 411 too. **PAY, keep 306.** The rise is that reading the plan's result goes through `_pipeline`, which carries every read of the solve. Give the HubWriteBuffer its own cached_property `_plan_hub` beside it: the views and the `.hub.` calls use that, and SolvePipeline takes it as its third argument, as it does now. Tried: exactly 306, score unchanged, views and separate instances behave. Costs 1 line (one-line form) on class_excess_loc, max_class_loc and module_excess_loc, to be given back. It is production code: the goldens run again. If no production change is wanted now, raise to 411 and hand it on. Carry: R13-SEAM-LIFECYCLE
5. archscore.coordinator_private_reach, 18 (tests/ci_budgets.json): count right, no doubles: the 2 old, and 16 reads of views (8 thermal_params, 2 thermal_model, 2 accuracy, 2 away_state, 1 mold_floor_series, 1 solve_failures). **RAISE to 18.** No small payment; no plan group owns it.

## Other claims, checked
- Finders' harnesses, main to head: unlisted reach 5 to 0; protocol rows 24 to 0; orphans 1 to 0; unread fields 10 to 7, attributes 9 to 8; recorded slack to 0; planted seams accepted 1 of 2 to 0 (2 of 2 at the finder's baseline); planted payload read accepted 1 to 0.
- Cycle lane, run direct: doubled payload fails 5 of 5, clean passes 5 of 5. Card: minimum 16.05 on wi-temp and 0.605 on wi-quiet-frac each fail the new check; the unedited card passes.
- My own 21 mutants of the structure rules: 20 killed, 1 survived (note 4).
- class_ratchet.py at the head: rc 0. Deleted production members: no reader left; the production diff is deletions only.
- dS +1.0000 is one deleted function, as the body says. Weights and expected.json are untouched. The 45 corpus commits use vectors stored by the old counters, so that they hold proves nothing about the new ones. I re-measured the 5 newest pairs: no verdict changes, one dS moves 0.058 to 0.073.
- Body contract: 0 errors. Title and body say what the diff does.

## Notes
1. `## Raise justification` must name the payments of rows 1 and 4, and say 16 to 6, not 16 to 0, for the public snapshot: the two `_ctx` writes stay. Carry: this pull request's row commit
2. The corrected score still falls to a respelling: `thermal_params = _view("_ctx._thermal_params")` takes 18 to 10 with no code improved. The old counter saw no view, so it is no step back. Counting a path whose last name is private closes it. Carry: R13-ONE-FACT-ONE-OWNER
3. About 25 to 30 of the 411 are names that are no coordinator state (prices, series, timestamp, outdoor_temps, humidity, channel_pins): an old imprecision of the escape analysis, spread to five seams. The `_plan_hub` payment removes the spread. Carry: R13-SEAM-LIFECYCLE
4. Dropping "module" from the function-local import kinds turns no self-check red and moves no row today: that branch needs a control. Carry: this pull request's row commit
5. Class ratchet: the message is clear (`set count=n`). Two pull requests each closing a seam of one class merge as text and leave the record one high: the batch box test stops them, single merges from older runs turn main red. It is not among the known join reds. Carry: the merge instrument's proposal list
6. Re-read the plan's predictions for the three corrected score terms before the first refactoring. Carry: R13-ONE-FACT-ONE-OWNER
