| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D14-s1-01 | copy_minority |  | 23 | by-hand | to_zero | 0 | moved | False | 0 | 0.43 | 1.000 | tree unchecked |
| D14-s1-02 | dup |  | 9 | by-hand | down | 8 | moved | False | by-hand | 0.48 | 1.000 | tree unchecked |
| D14-s1-03 | reddened |  | 8 | by-hand | to_zero | 0 | moved | False | by-hand | 0.52 | 1.000 | tree unchecked |
| D14-s1-04 | posts_same_head | $(grep | 2 | no | down | 1 | moved | False | by-hand | 0.52 | 1.0 | tree unchecked |
| D14-s1-71 | total_outliers |  | 8 | by-hand | up | 4 | wrong-direction | True | 0 | 0.52 | 1.000 | tree unchecked |
| D14-s1-72 | loop_thread_simulate_step_calls |  | 1 | by-hand | to_zero | 0 | moved | False | 0 | 0.52 | 1.000 | tree unchecked |
| D14-s1-73 | lost_kw |  | 6.000 | by-hand | up | 6.000 | not-moved | True | 0.000 | 0.64 | 1.000 | tree unchecked |
| D14-s1-74 | orphaned_handoff_stranded |  |  | by-hand | up | 1 | by-hand |  | 0 | 0.64 |  | tree unchecked; rc=1; load1 from batch; no thread_factor |
| D14-s1-75 | day_counter_inflations |  | 3 | by-hand | up | 3 | not-moved | True | 0 | 0.64 | 1.000 | tree unchecked |
