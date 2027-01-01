| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D7-s3-09 | valve_distinct_targets |  | 1 | by-hand | up | 2 | moved | False | 1 | 0.72 | 1.000 | tree unchecked |
| D7-s3-10 | slot_b_reads |  | 0 | by-hand | up | 1 | moved | False | by-hand | 0.81 | 1.000 | tree unchecked |
| D7-s3-11 | orphan_functions |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 0.84 | 1.000 | tree unchecked |
| D7-s3-71 | no_living_doc_prose |  |  | by-hand | down |  | by-hand |  | by-hand | 0.85 |  | tree unchecked; load1 from batch; no thread_factor |
| D7-s3-72 | no_direct_test_import |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.85 |  | tree unchecked; load1 from batch; no thread_factor |
| D7-s3-73 | unref_dataclass_fields |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.85 |  | tree unchecked; load1 from batch; no thread_factor |
| D7-s3-74 | write_only_self_no_test |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.85 |  | tree unchecked; load1 from batch; no thread_factor |
