| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D7-s4-01 | duplication_copies |  | 3 | by-hand | to_zero | 0 | moved | False | by-hand | 1.89 | 1.0 | tree unchecked |
| D7-s4-03 | params_over_10 |  | 6 | by-hand | down | 4 | moved | False | by-hand | 2.65 | 1.0 | tree unchecked |
| D7-s4-05 | card_rule_copies |  | 12 | by-hand | down | 3 | moved | False | by-hand | 2.56 | 1.0 | tree unchecked |
| D7-s4-72 | baseline_total |  |  | by-hand | down |  | by-hand |  |  | 2.52 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
| D7-s4-74 | layer_violations |  |  | by-hand | to_zero |  | by-hand |  |  | 2.52 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
| D7-s4-76 | dup_zero_share_of_target |  |  | by-hand | down |  | by-hand |  |  | 2.52 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
| D7-s4-78 | unpatched_raised |  | 1 | by-hand | to_zero | 0 | moved | False | 10 | 2.52 | 1.0000 | tree unchecked |
