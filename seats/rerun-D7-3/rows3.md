| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D7-s3-75 | dead_locals |  |  | by-hand | down |  | by-hand |  | by-hand | 0.79 |  | tree unchecked; load1 from batch; no thread_factor |
| D7-s3-76 | unused_ext_imports |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.79 |  | tree unchecked; load1 from batch; no thread_factor |
| D7-s3-77 | disagree_numeric_coercion | {d_num} |  | by-hand | down |  | by-hand |  | by-hand | 0.79 |  | tree unchecked; load1 from batch; no thread_factor |
| D7-s3-78 | disagree_isinstance_bool | {d_bool} |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.79 |  | tree unchecked; load1 from batch; no thread_factor |
| D7-s3-79 | disagree_clamp_nan_order | {d_clamp} |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.79 |  | tree unchecked; load1 from batch; no thread_factor |
| D7-s3-80 | disagree_leaf_sanitizers | {d_san} |  | by-hand | down |  | by-hand |  | by-hand | 0.79 |  | tree unchecked; load1 from batch; no thread_factor |
| D7-s3-81 | sc_pre_floor_ha_shim |  |  | by-hand | down |  | by-hand |  | by-hand | 0.79 |  | tree unchecked; load1 from batch; no thread_factor |
