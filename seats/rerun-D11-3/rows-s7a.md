| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D11-s7-01 | unproven_lanes |  | 6 | by-hand | to_zero | 0 | moved | False | 0 | 0.08 | 1.0 |  |
| D11-s7-03 | unnoticed |  |  | by-hand | down |  | by-hand |  | by-hand | 3.71 |  | rc=-15; load1 from batch; no thread_factor |
| D11-s7-04 | false_red_claims |  | 1 | by-hand | to_zero | 0 | moved | False | 0 | 3.71 | 1.0 |  |
| D11-s7-05 | unnoticed |  | 20 | by-hand | to_zero |  | by-hand |  | by-hand | 2.34 | 1.0 |  |
