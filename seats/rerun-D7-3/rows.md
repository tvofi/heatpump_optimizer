| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D7-s3-01 | degree_targets_missent |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 0.10 | 1.000 | tree unchecked |
| D7-s3-02 | weights_changed_by_learning_on |  | 6 | by-hand | to_zero | 0 | moved | False | by-hand | 0.33 | 1.000 | tree unchecked |
| D7-s3-03 | running_powers_disagreeing |  | 5 | by-hand | to_zero | 0 | moved | False | by-hand | 0.33 | 1.000 | tree unchecked |
| D7-s3-04 | metered_disagreeing |  | 38 | by-hand | down | 3 | moved | False | by-hand | 0.33 | 1.000 | tree unchecked |
| D7-s3-05 | stale_verdicts_disagreeing |  | 7 | by-hand | to_zero | 0 | moved | False | by-hand | 0.38 | 1.000 | tree unchecked |
| D7-s3-06 | points_lost |  | 372 | by-hand | to_zero | 0 | moved | False | by-hand | 0.38 | 1.000 | tree unchecked |
| D7-s3-07 | never_read_by_the_package |  | 12 | by-hand | down | 4 | moved | False | by-hand | 0.48 | 1.001 | tree unchecked |
| D7-s3-08 | parameters_ignored |  | 5 | by-hand | to_zero | 0 | moved | False | by-hand | 0.59 | 1.000 | tree unchecked |
| D7-s3-09 | valve_distinct_targets |  | 1 | by-hand | up | 2 | moved | False | 1 | 0.72 | 1.000 | tree unchecked |
| D7-s3-10 | slot_b_reads |  | 0 | by-hand | up | 1 | moved | False | by-hand | 0.81 | 1.000 | tree unchecked |
| D7-s3-11 | orphan_functions |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 0.84 | 1.000 | tree unchecked |
| D7-s3-71 | no_living_doc_prose |  | 29 | by-hand | down | 28 | moved | False | by-hand | 0.37 | 1.000 | tree unchecked |
| D7-s3-72 | no_direct_test_import |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 0.62 | 1.000 | tree unchecked |
| D7-s3-73 | unref_dataclass_fields |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 0.73 | 1.000 | tree unchecked |
| D7-s3-74 | write_only_self_no_test |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 0.77 | 1.000 | tree unchecked |
| D7-s3-75 | dead_locals |  | 3 | by-hand | down | 2 | moved | False | by-hand | 0.79 | 1.000 | tree unchecked |
| D7-s3-76 | unused_ext_imports |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 0.82 | 1.000 | tree unchecked |
| D7-s3-77 | disagree_numeric_coercion | {d_num} | 6 | no | down | 2 | moved | False | by-hand | 0.85 | 1.000 | tree unchecked |
| D7-s3-78 | disagree_isinstance_bool | {d_bool} | 5 | no | to_zero | 0 | moved | False | by-hand | 0.86 | 1.000 | tree unchecked |
| D7-s3-79 | disagree_clamp_nan_order | {d_clamp} | 1 | no | to_zero | 0 | moved | False | by-hand | 0.87 | 1.000 | tree unchecked |
| D7-s3-80 | disagree_leaf_sanitizers | {d_san} | 5 | no | down | 4 | moved | False | by-hand | 0.88 | 1.000 | tree unchecked |
| D7-s3-81 | sc_pre_floor_ha_shim |  | 4 | by-hand | down | 2 | moved | False | by-hand | 0.89 | 1.000 | tree unchecked |
