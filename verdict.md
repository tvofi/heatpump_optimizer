Fix review: merge b3c1a23cc55611a390d4aac5e107fdd7f5f3b9c3

pending-ci: gate

Fast delta review of PR #4951 (fix/r12-batch-h-v1131, refs/heads/handoff/r12-batch-h-v1131-r2 at b3c1a23cc55611a390d4aac5e107fdd7f5f3b9c3) over 661f09d7ee029a9a4373640134df417da83b5752, merged with origin/main 5058e9d1086f.

## Delta inspected
- Zero touches to VERSION, manifest.json, or RELEASE_NOTES.md across 5058e9d1086f...b3c1a23cc556.
- Zero budget raises: tests/features_frozen_budgets.json lines strictly lowered 105525 -> 105522; tests/structure_budgets.json strictly lowered class_excess_loc 15400 -> 15372, coordinator_multiassigned_attrs 89 -> 87, max_class_loc 6626 -> 6594, module_excess_loc 19719 -> 19653, seam_cut_total 400 -> 399.
- Commit 07452692862b: inlined _VALVE_OUTLET_SELECT in config_flow.py, deduped splits(pick) in heatpump-optimizer-card.js, updated docs/configuration.md label, added const.py resolution in tools/audit/enumerate.py, lowered features_frozen_budgets.json lines, and added 5 slab_seed.py mutation pins.
- Merge 8331514a794d (origin/main 5058e9d1086f): store.py matches origin/main with zero diff; store_schema.py ported _EMITTERS, emitter_evidence/{position,windows,scores/#,ends/#}, fuse_advisor_due, and cooling_configured; tests/features_model.py switched to store_schema and dropped the look-back span moved to tests/features_actuation.py on main; tests/closures_recorded/{class_ratchet,features,features_cycle,structure,typing_ruler}.py.json kept origin/main recordings.
- Commit b3c1a23cc556: recorded module_excess_loc 19655 -> 19653 in tests/structure_budgets.json.

## Fast checks passed
- python3 tools/audit/archscore/gate.py --base 5058e9d1086f --head HEAD --body /dev/null: PASS (dS +0.0341 IMPROVES, no gate metric rose)
- python3 tests/mutation_table.py --scope changed --base 5058e9d1086f --max 0: MUTATION TABLE PASSED (empty pool; 251 unpinned <= 254)
- python3 tools/audit/enumerate.py --self-test: SELF-TEST passed (180 arms)
- dev/audit/harnesses/features_freeze.py tree_refusals: []
- python3 tests/structure.py: STRUCTURE RATCHET PASSED (115 counting rules hold)
- python3 tools/audit/seat/ref_privacy.py --check: 0 refused

Not run (deferred to Linux CI): full tests/entities.py and tests/features_plan.py.
