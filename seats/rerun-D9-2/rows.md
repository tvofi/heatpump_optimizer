| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D9-s3-01 | scenarios |  | 55 | by-hand | up | 56 | moved | False | 55 | 1.31 | 1.0003 | tree unchecked |
| D9-s3-02 |  |  |  | by-hand | up |  | by-hand |  | by-hand | 0.93 | 1.0000 | tree unchecked |
| D9-s3-03 |  |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.95 |  | tree unchecked; no thread_factor |
| D9-s3-04 |  |  |  | by-hand | down |  | by-hand |  | by-hand | 0.95 |  | tree unchecked; rc=1; load1 from batch; no thread_factor |
| D9-s3-71 | sweep_count |  | 55 | by-hand | up |  | by-hand |  | 55 | 0.924316 | 1.00003 | tree unchecked |
| D9-s3-72 | sweep_count |  | 55 | by-hand | up |  | by-hand |  | 55 | 0.924316 | 1.00003 | tree unchecked |
| D9-s3-73 |  |  |  | by-hand | up |  | by-hand |  | by-hand | 0.92 |  | tree unchecked; rc=1; load1 from batch; no thread_factor |
| D9-s3-74 | sweep_count |  | 55 | by-hand | up |  | by-hand |  | 55 | 0.924316 | 1.00003 | tree unchecked |
| D9-s3-75 | work_drift_compare_required_args |  | 5 | by-hand | to_zero |  | by-hand |  | 5 | 0.924316 | 0.999953 | tree unchecked |
| D9-s3-76 |  |  |  | by-hand | up |  | by-hand |  | by-hand | 0.891113 | 1.00005 | tree unchecked |
