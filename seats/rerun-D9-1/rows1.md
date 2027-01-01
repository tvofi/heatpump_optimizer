| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D9-s1-01 | n2000_t10.loop_hold_pi_ms_at_F5 |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.15332 | 1 | tree unchecked |
| D9-s1-02 | tank.l35.cpu_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  |  | 0.95752 | 1.38015 | tree unchecked; re-take: thread_factor > 1.05; null rc=1 |
| D9-s1-03 | coil.wood_coil_start_stop.cpu_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  | by-hand | 0.998535 | 1.81907 | tree unchecked; re-take: thread_factor > 1.05 |
| D9-s1-04 | solver_cpu_per_cycle_max_pi_s_at_F5 |  |  | by-hand | down |  | by-hand |  | by-hand | 1.08 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1 |
| D9-s1-71 | valve_storage_small_tank_proc_ms |  | 37931.28 | by-hand | down |  | by-hand |  |  | 1.008 | 1.0001 | tree unchecked |
| D9-s1-72 | max_row_pi_s |  | 151.066 | by-hand | up |  | by-hand |  | by-hand | 1.035 | 1.0001 | tree unchecked |
| D9-s1-73 | max_gap_ms |  | 610.98 | by-hand | up |  | by-hand |  | 3.86 | 1.032 | 1.0000 | tree unchecked |
