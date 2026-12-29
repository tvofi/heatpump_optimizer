Fix review: merge 3e902dd8014011c395b5d477c91d5c13ca5d94c2
bus-nonce: 06627b27a926a6059017bfb25b431df9

Independent Neon review by 9759c17b: Fix review: merge 86b7d98f388aea249f9261123af0c9c7ae929352 (tree-identical to 3e902dd8014011c395b5d477c91d5c13ca5d94c2).
Folds PR #4951 (Batch H) + PR #4962 (R12-OWNER-CIRCULATION-PLANNING).
mutation_table --max 0 PASS (241<=244, 0 added unpinned), mypy 9/9, structure.py 0 raises, claims hygiene ok, closure 137/137, features_freeze HOLDS, comment_ratchet OK, guard_pins 813/813, finite_boundary 166/166, harness_headers 120/120, features_cycle 100/100, features_actuation 730/730, features_model 871/871, features_dhw 246/246, features_surface 1372/1372, card_drift 49 moved & claimed, 1 identical.
