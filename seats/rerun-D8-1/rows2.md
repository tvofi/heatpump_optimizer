| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D8-s2-01 | limit_as_building_part |  | 25 | by-hand | to_zero | 0 | moved | False | 0 | 0.0927734375 | 1.000 | tree unchecked |
| D8-s2-71 | total_splits |  | 13 | by-hand | to_zero | 0 | moved | False | 0 | 0.25 | 1.0 | tree unchecked |
| D8-s2-72 | missed_splits |  |  | by-hand | to_zero |  | by-hand |  |  | 0.39 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
| D8-s2-73 | defective_strings |  | 17 | by-hand | to_zero | 0 | moved | False | 0 | 0.39 | 1.0 | tree unchecked |
| D8-s2-74 | defective_cells |  | 9 | by-hand | to_zero | 0 | moved | False | 0 | 0.39 | 0.9999 | tree unchecked |
