Fix done: a792550547a6d9d72d6eaf4f99245385db92b9da
# fix-r13-seam-pins

Group R13-SEAM-PINS: #5166 (D17-s3-01) and #5457 (D7-s4-04), both met. No carries. Branch refs/heads/handoff-wip/r13-seam-pins, on refs/heads/handoff-wip/r13-solve-record-wip at e3455b4659. TITLE.txt and BODY.md are beside this file.

## Answer to the decision
It may open as a pull request once R13-SEAM-SOLVE-RECORD has merged or has its reds repaired: four inherited reds (below) stand on that branch, none on this change.

## The open point: the run-up line
The release as it stood was late in a house that loses 15 % more heat than the model says. The run-up is now planned with that loss and 0.15 K over the floor, and a running pump runs on into a run-up at most an hour ahead. Measured at both ends on 20 replanned days over 16 kinds of house, 19 of them with the tank beside the room:

- Worst case against the base: 3.24 K h and 0.60 K colder with the old line, 0.63 K h and 0.13 K now.
- Strictly, single-zone houses still run colder than on the base by 0.04 to 0.13 K (0.17 to 0.63 K h) under a 20 h off order, and floor heating on both storeys by 0.01 K (0.10 K h). The release is not the cause: the base, ordered off only for the 1 to 5.5 hours this branch keeps off, reads the same within 0.02 K and 0.09 K h (five single-zone kinds measured). Taking that away means not keeping the order, which is #5166 itself. **This is a judgement for the reviewer.**
- No tank is colder; seven cases had one 0.42 K under, now 0.02. Starts 50 to 49. Hand-arranged days are warmer by 0.2 K.

## Group checks
- Structure budgets: none raised; class_excess_loc 13701 to 13551, functions_cc_over_15 23 to 22, module_excess_loc 16340 to 16290.
- Architecture score against the base: dS +1.5850 IMPROVES, private_cross_module 2 to 0 (the number of #5457), no gate metric rises; duplication_copies and params_over_10 unchanged.
- No comparison of a pin with 0.5 outside manual_plan: a check in tests/manual_plan.py.
- Finder's F1: 8.264 kWh to 0.417. Not 0: the house at -8 C begins its run-up 3.5 h in.
- Null control: 0 of 208 single plans without a release differ, of 618.
- Mutants: 36 added sites, 36 killed.
- Behaviour that changed on purpose: one check in tests/manual_plan.py (a hot-water slot arranged by hand now fills the tank itself, over two steps) and the list of imports in tests/features_cycle.py (solve_lead asks manual_plan, which loads no solver).

## Gate
GATE_SCOPE=auto chose MODE: FULL (tests/guard_pins.py.orig is unclassified) and ran to its end, before the last test and ledger commits: four scripts red. tests/closure.py selftest was this branch's, an entry out of order, repaired and green since. Three are inherited from e3455b4659:
- tests/features.py, "R10-SOLVER D9-s1-01 (positive control)", red on the base;
- tests/features_plan.py, "a space solve whose objective raises ends as a failed plan (#5222)", red on the base;
- tests/entities.py, the unclassified file tests/guard_pins.py.orig, tracked on the base by mistake.
Run again at the head and green: manual_plan, guard_pins, features_cycle, typing_ruler, structure, harness_headers, doc_claims, closure selftest and no-copies. The last production edits (types, one slice) changed 0 of 70 plans.
prepr (scoped, code steps skipped) refuses one step: no clean merge with main, for tests/seam_map.json. The base alone conflicts there too. Red history was not read.

## Not done
- A merge of main: it belongs to the base branch first. After it, the structure table, closures and seam map are to be checked again.
- Closures were not derived again; the harness's three rows were added by hand.

## Notes
- solve_lead.py and dhw_charges.py are outside the group's file list; its check on comparisons asks for them. coordinator.py is untouched.
- In optimizer.py, what must follow when the objective moves: _room_over unpacks _solve_objectives and calls _space_scope; _release_pins reads _judged.
- r13-repairs-joined and r13-hotfix-freq-split touch none of these files but the structure table.
