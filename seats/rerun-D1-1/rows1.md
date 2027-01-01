| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1-s1-01 | stale_step |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.71 | 1.074 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-03 | reload_lost |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.79 | 1.081 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-72 | race_failures |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.84 | 1.408 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-74 | missed_executor_sites |  | 8 | by-hand | to_zero | 0 | moved | False | by-hand | 1.84 | 1.000 | tree unchecked |
| D1-s1-76 | early_cutoff_released_wiring_leaked |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.84 | 1.042 | tree unchecked |
| D1-s1-78 | legionella_post_unload_action |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.84 | 1.049 | tree unchecked |
