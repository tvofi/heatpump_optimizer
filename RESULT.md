Fix review: request-changes 12be81e8de5e17fe6ab025624e42e45fd8c101b4

## Block
- harness: `python3 -I tools/audit/enumerate.py --self-test` is red at the head and green at 4a56951fdb (184 arms). The census reads the new entity rule; the self-test still plants the old `FACTORY_KEPT` and ends in `Refuse ... over ENTRY_KEYS` at the first d1-inputs arm. `instrument-self-tests` runs it (step self-tests-outside-seat, which the scope tool selects for this diff). Two lines mend it: plant `ENTRY_KEYS` and the new comprehension, and replace the arm that edits `isinstance(key, str)` by one that plants another `ENTRY_KEYS` rule. Tried in a copy: 184 arms pass. Carry: R13-MEASURES-HONEST

- metric-gamed: coordinator_module_reach 16: a small payment was missed, and it makes the code sounder. `CoordinatorContext.publish` and `publish_config` return the new context, and the coordinator's own 8 call sites store it in `self._ctx`; the immutable record then writes nobody's private member. Tried in a copy, 12 production lines: 10 in place of 16, seam_cut_total 305 in place of 300 (main's record is 305), coord_footprint 2070 to 2068, every other structure row I read and the rest of the score vector equal. Commands, stores and cycles of two houses equal to the byte; typing, cycle, dhw and actuation suites green. 14 test call sites and one harness pass the old argument and need the edit (features_inputs and features_surface stop on it). It is none of the body's six payments, and it differs from the last verdict's ruling on this row, so the lead decides if the two disagree. Carry: R13-MEASURES-HONEST

## The three raises (rule 2, decision 0013)
Measured by me, old / corrected counter on the same tree, equal at 9b111749ab and at 4a56951fdb: 9 / 16, 70 / 74, 2 / 18. The head reads 16, 74, 18. So each rise is the count alone.
- coordinator_module_reach 16: NO. Raise to 10 after the payment above. What is left is 10 reads by CoordinatorDiagnostics, all there before and not seen.
- coordinator_multiassigned_attrs 74: YES. Each of the four named attributes has a second writer; joining them is R13-SEAM-FEEDS's move.
- archscore.coordinator_private_reach 18: YES. 16 reads through public views; no cheap payment found that is more than a respelling.
The two payments are sound: one owner for the keys, and one buffer that the pipeline is handed. const_modules_over_50 reads 4, seam_cut_total 300 (corrected 410 before).

## Answers
- Last verdict (b8605d7d6b): rows 1 and 4 paid, notes 1 and 4 done, 2, 3 and 6 carried in the body, 5 told there. Nothing left open.
- Deleted function: `learning_freeze.space_evidence` has no reader at 4a56951fdb; the uses left are the method of that name. dS +1.0000 with the head's scorer, +0.0000 NULL with the base's, both run by me. The body says both and why: not misleading.
- Pin: the guard's line now reads `_plan_hub`, so its anchor moved. With the guard off, features_cycle.py fails 3 of 105; clean it passes.
- Six closures (arch_score, backtest, edge, optimality, stress, validate): entry_config now imports replay_doc. No closure holds the first without the second.
- Whole at this head, by me: entities.py 3535 passed, doc_claims.py rc 0. Also rc 0: structure, class_ratchet, debug_collect, features_cycle, arch_score, ci_predict and field_coverage self-tests. features_plan.py rc 0 too.
- Null control of my own, 4a56951fdb against the head, with a reload or restart and one planted failed solve: one zone with radiators and no hot water, one zone with a tank, two zones with a valve (16 cycles). Commands, stores and cycle records equal to the byte in all three but for the clock stamp first_solve_pending_since. The valve house is so only under equal load (2 runs of each tree, all four equal); under uneven load 4a56951fdb differs from itself in plans and stores, never in commands.
- Merges: clean with 15423b9ab7 and with r13-removal-main (aaf8770bb7), no conflict; structure.py passes on the second joined tree.
Docs: none: no value, text or entity a user sees changes | none | none
