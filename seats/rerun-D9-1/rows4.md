| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D9-s1-02 | tank.l35.cpu_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  |  | 1.00146 | 1.32689 | tree unchecked; re-take: thread_factor > 1.05 |
| D9-s1-03 | coil.wood_coil_start_stop.cpu_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  | by-hand | 1 | 1.47465 | tree unchecked; re-take: thread_factor > 1.05 |
| D9-s1-04 | solver_cpu_per_cycle_max_pi_s_at_F5 |  | 189.357 | by-hand | down | 116.093 | moved | False | by-hand | 0.984863 | 1.00025 | tree unchecked |
