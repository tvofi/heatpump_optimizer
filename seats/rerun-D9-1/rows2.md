| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D9-s1-74 | baseline_worst_max_gap_ms |  | 157.78 | by-hand | up |  | by-hand |  |  | 1.037 | 1.0281 | tree unchecked |
| D9-s1-75 | loop_thread_ms |  | 157.191 | by-hand | up |  | by-hand |  | 0.052 | 1.037 | 1.0000 | tree unchecked |
| D9-s1-76 | max_dhw_build_total_cpu_ms |  | 221.90 | by-hand | down | 70.42 | moved | False | 5.75 | 1.034 | 1.0025 | tree unchecked |
| D9-s1-77 | max_opt_pi_s |  | 200.069 | by-hand | up | 143.385 | wrong-direction | True | 52.175 | 1.095 | 1.0001 | tree unchecked |
