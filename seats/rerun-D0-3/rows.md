| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D0-s3-01 | surplus_sek |  | 5.0823 | by-hand | down | 1.6609 | moved | False | by-hand | 1.02 | 1.005 | tree unchecked |
| D0-s3-71 | vs_09h_energy_lost_kwh |  | 13.5000 | by-hand | to_zero | 0.0000 | moved | False | by-hand | 1.032 | 1.2627 | tree unchecked; re-take: thread_factor > 1.05 |
| D0-s3-72 | max_gap_sek |  | 3.437679 | by-hand | to_zero | 0.000000 | moved | False | by-hand | 0.874 | 1.0131 | tree unchecked |
| D0-s3-73 | st_wc_regret_sek |  | 0.286550 | by-hand | down | 0.015000 | moved | False | by-hand | 0.740 | 1.0004 | tree unchecked |
