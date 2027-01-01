| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D9-s1-01 | n2000_t10.loop_hold_pi_ms_at_F5 |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.15332 | 1 | tree unchecked |
| D9-s1-02 | tank.l35.cpu_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  |  | 0.95752 | 1.38015 | tree unchecked; re-take: thread_factor > 1.05; null rc=1 |
| D9-s1-03 | coil.wood_coil_start_stop.cpu_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  | by-hand | 0.998535 | 1.81907 | tree unchecked; re-take: thread_factor > 1.05 |
| D9-s1-04 | solver_cpu_per_cycle_max_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  | by-hand | 1.08 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1 |
| D9-s1-71 | valve_storage_small_tank_proc_ms |  | 37931.28 | by-hand | down |  | by-hand |  |  | 1.008 | 1.0001 | tree unchecked |
| D9-s1-72 | max_row_pi_s |  | 151.066 | by-hand | up |  | by-hand |  | by-hand | 1.035 | 1.0001 | tree unchecked |
| D9-s1-73 | max_gap_ms |  | 610.98 | by-hand | up |  | by-hand |  | 3.86 | 1.032 | 1.0000 | tree unchecked |

| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D9-s1-74 | baseline_worst_max_gap_ms |  | 157.78 | by-hand | up |  | by-hand |  |  | 1.037 | 1.0281 | tree unchecked |
| D9-s1-75 | loop_thread_ms |  | 157.191 | by-hand | up |  | by-hand |  | 0.052 | 1.037 | 1.0000 | tree unchecked |
| D9-s1-76 | max_dhw_build_total_cpu_ms |  | 221.90 | by-hand | down | 70.42 | moved | False | 5.75 | 1.034 | 1.0025 | tree unchecked |
| D9-s1-77 | max_opt_pi_s |  | 200.069 | by-hand | up | 143.385 | wrong-direction | True | 52.175 | 1.095 | 1.0001 | tree unchecked |

| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D9-s2-71 | rec_attrs_compact |  | 33724 | by-hand | down | 25208 | moved | False | by-hand | 0.94 | 1.0036 | tree unchecked |
| D9-s2-72 | ru_maxrss_mib |  | 122.39 | by-hand | down | 113.05 | moved | False | by-hand | 0.97 | 1.0005 | tree unchecked |

| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D9-s1-02 | tank.l35.cpu_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  |  | 1.00146 | 1.32689 | tree unchecked; re-take: thread_factor > 1.05 |
| D9-s1-03 | coil.wood_coil_start_stop.cpu_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  | by-hand | 1 | 1.47465 | tree unchecked; re-take: thread_factor > 1.05 |
| D9-s1-04 | solver_cpu_per_cycle_max_pi_s_at_F5 |  | 189.357 | by-hand | down | 116.093 | moved | False | by-hand | 0.984863 | 1.00025 | tree unchecked |

Rows of shard 4 (D9-s1-02..04) replace those of shard 1.
