| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D12-s1-01 | parked_hours_cold |  | 9 | by-hand | to_zero | 0 | moved | False | 0 | 1.83 | 1.00 | tree unchecked |
| D12-s1-02 | raised |  | 8 | by-hand | to_zero | 0 | moved | False | 0 | 1.36 | 1.00 | tree unchecked |
| D12-s1-71 | baseline_leaked_signals |  | 4 | by-hand | to_zero | 0 | moved | False | 1 | 1.33 | 0.9999 | tree unchecked |
| D12-s1-72 | baseline_missed_rows |  | 36 | by-hand | to_zero | 0 | moved | False | 19 | 1.33 | 1.0000 | tree unchecked |
| D12-s1-73 | omitted_entity_fields |  | 3 | by-hand | to_zero | 0 | moved | False | 240 | 1.28 | 1.0000 | tree unchecked |
| D12-s1-74 | baseline_failed_modules |  |  | by-hand | to_zero |  | by-hand |  |  | 1.26 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
