| round | rows | fixed in production | distinct fixing PRs | by body/escape | by group | escapes | median work_h | median lines |
|---|---|---|---|---|---|---|---|---|
| 9 | 130 | 71 | 17 | 64 | 7 | 0 | 7.7 | 142 |
| 10 | 241 | 96 | 62 | 77 | 19 | 18 | 24.84 | 204.0 |
| 11 | 354 | 90 | 17 | 90 | 0 | 0 | 80.28 | 322 |
| 12 | 672 | 85 | 12 | 28 | 57 | 0 | 49.14 | 349.0 |

rows with a measured tree: 1397 of 1397; functions looked up 9639, not in that tree 61

| arm | fixed rows with the arm in a touched function | open merges where it moved down / up |
|---|---|---|
| card_clone_copies | 0 | 3 / 1 |
| card_dead_definitions | 0 | 1 / 1 |
| card_rule_copies | 0 | 2 / 1 |
| computed_attr_access | 55 | 0 / 0 |
| coord_footprint | 255 | 27 / 6 |
| coordinator_multiassigned_attrs | 165 | 4 / 0 |
| coordinator_private_reach | 12 | 0 / 0 |
| dead_members | 44 | 2 / 0 |
| duplication_copies | 132 | 10 / 0 |
| family_orphan_overrides | 0 | 0 / 0 |
| family_splits | 0 | 0 / 0 |
| hub_solve_writes | 40 | 1 / 0 |
| import_cycle_modules | 0 | 0 / 0 |
| layer_violations | 91 | 3 / 1 |
| literal_clone_copies | 269 | 1 / 0 |
| params_over_10 | 41 | 2 / 0 |
| private_cross_module | 211 | 5 / 0 |
| public_unused | 35 | 0 / 0 |
| reflective_writes | 24 | 1 / 0 |
| shape_copies | 47 | 4 / 0 |
| shared_inplace_writes | 62 | 5 / 0 |
| unread_private_globals | 0 | 0 / 0 |
| untyped_payload_keys | 0 | 0 / 0 |
| unused_boundary_imports | 9 | 1 / 0 |

| round | merges | with vectors | change classes | median reviewed heads | with a red run / runs still kept | with a conflict / not squashed |
|---|---|---|---|---|---|---|
| 10 | 130 | 54 | defect 50, unlabelled 46, owner-request 21, feature 7, structure 6 | 1.0 | 120 / 130 | 49 / 130 |
| 11 | 168 | 30 | unlabelled 121, defect 28, feature 17, structure 2 | 1.0 | 167 / 168 | 101 / 168 |
| 12 | 14 | 8 | defect 11, unlabelled 2, feature 1 | 1.0 | 13 / 14 | 9 / 14 |
