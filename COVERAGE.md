| round | rows | fixed in production | distinct fixing PRs | by body/escape | by group | escapes | median work_h | median lines |
|---|---|---|---|---|---|---|---|---|
| 9 | 130 | 70 | 17 | 63 | 7 | 0 | 7.7 | 142 |
| 10 | 241 | 94 | 62 | 75 | 19 | 18 | 24.84 | 204.0 |
| 11 | 354 | 78 | 16 | 78 | 0 | 0 | 71.52 | 315.0 |
| 12 | 672 | 79 | 11 | 22 | 57 | 0 | 51.14 | 353 |

rows with a measured tree: 1397 of 1397; functions looked up 9108, not in that tree 50

| arm | fixed rows with the arm in a touched function | open merges where it moved down / up |
|---|---|---|
| card_clone_copies | 0 | 5 / 1 |
| card_dead_definitions | 0 | 1 / 1 |
| card_rule_copies | 0 | 4 / 2 |
| computed_attr_access | 52 | 1 / 0 |
| coord_footprint | 242 | 60 / 34 |
| coordinator_multiassigned_attrs | 158 | 8 / 0 |
| coordinator_private_reach | 12 | 1 / 0 |
| dead_members | 42 | 2 / 0 |
| duplication_copies | 123 | 17 / 0 |
| family_orphan_overrides | 0 | 0 / 0 |
| family_splits | 0 | 0 / 0 |
| hub_solve_writes | 40 | 2 / 0 |
| import_cycle_modules | 0 | 0 / 0 |
| layer_violations | 82 | 5 / 1 |
| literal_clone_copies | 256 | 10 / 0 |
| params_over_10 | 41 | 2 / 1 |
| private_cross_module | 202 | 7 / 0 |
| public_unused | 34 | 0 / 0 |
| reflective_writes | 20 | 2 / 0 |
| shape_copies | 45 | 8 / 0 |
| shared_inplace_writes | 60 | 6 / 0 |
| unread_private_globals | 0 | 0 / 0 |
| untyped_payload_keys | 0 | 0 / 0 |
| unused_boundary_imports | 9 | 1 / 0 |

| round | merges | with vectors | change classes | median reviewed heads | with a red run / runs still kept | with a conflict / not squashed |
|---|---|---|---|---|---|---|
| 10 | 130 | 130 | defect 50, unlabelled 46, owner-request 21, feature 7, structure 6 | 1.0 | 120 / 130 | 49 / 130 |
| 11 | 168 | 168 | unlabelled 121, defect 28, feature 17, structure 2 | 1.0 | 167 / 168 | 101 / 168 |
| 12 | 14 | 14 | defect 11, unlabelled 2, feature 1 | 1.0 | 13 / 14 | 9 / 14 |
