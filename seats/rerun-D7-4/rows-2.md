| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D7-s4-02 | literal_clone_copies |  | 97 | by-hand | down | 28 | moved | False | by-hand | 2.50 | 1.0 | tree unchecked |
| D7-s4-04 | private_cross_module |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 2.65 | 1.0 | tree unchecked |
| D7-s4-71 | baseline_private_reach |  |  | by-hand | to_zero |  | by-hand |  |  | 2.62 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
| D7-s4-73 | gapped_copies |  |  | by-hand | to_zero |  | by-hand |  |  | 2.49 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
| D7-s4-75 | private_cross_module |  |  | by-hand | to_zero |  | by-hand |  |  | 2.49 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
| D7-s4-77 | total_copies |  |  | by-hand | down |  | by-hand |  |  | 2.49 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
