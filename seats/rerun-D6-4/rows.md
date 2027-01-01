| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D6-s8-01 | sv_false |  | 15 | by-hand | down | 14 | moved | False | by-hand | 0.82 | 1.00 | tree unchecked |
| D6-s8-02 | card_false |  | 23 | by-hand | down | 22 | moved | False | by-hand | 1.78 | 1.00 | tree unchecked |
| D6-s8-03 | black_boxes |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 2.06 |  | tree unchecked; load1 from batch; no thread_factor |
| D6-s9-01 | da_contradicted |  | 29 | by-hand | to_zero | 0 | moved | False | 0 | 1.98 | 1.00 | tree unchecked |
| D6-s9-02 | curve_contradicted |  | 3 | by-hand | to_zero | 0 | moved | False | 0 | 1.98 | 1.00 | tree unchecked |
| D6-s9-03 | automations_contradicted |  | 8 | by-hand | to_zero | 0 | moved | False | 0 | 1.90 | 1.00 | tree unchecked |
| D6-s9-04 | index_contradicted |  | 6 | by-hand | to_zero | 0 | moved | False | 0 | 1.90 | 1.00 | tree unchecked |
| D6-s10-01 |  |  |  | by-hand |  |  | by-hand |  |  |  |  | harness not found |
| D6-s10-02 |  |  |  | by-hand |  |  | by-hand |  |  |  |  | harness not found |
| D6-s10-03 |  |  |  | by-hand |  |  | by-hand |  |  |  |  | harness not found |
| D6-s10-05 |  |  |  | by-hand |  |  | by-hand |  |  |  |  | harness not found |
| D6-s10-06 | stale_counts_missed |  |  | by-hand | down |  | by-hand |  | by-hand | 1.83 |  | tree unchecked; load1 from batch; no thread_factor |
